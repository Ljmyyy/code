import torch
import torch.nn as nn
import torch.nn.functional as F
from libcity.model.abstract_traffic_state_model import AbstractTrafficStateModel


class Mamba(AbstractTrafficStateModel):
    def __init__(self, config, data_feature):
        super().__init__(config, data_feature)

        # 从config获取参数
        self.num_nodes = data_feature.get('num_nodes', 1)
        self.feature_dim = data_feature.get('feature_dim', 1)
        self.output_dim = data_feature.get('output_dim', 1)

        self.input_window = config.get('input_window', 12)
        self.output_window = config.get('output_window', 12)
        self.hidden_dim = config.get('hidden_dim', 64)
        self.num_layers = config.get('num_layers', 2)
        self.dropout = config.get('dropout', 0.1)

        # 定义网络层 - 简化版本
        self.encoder = nn.LSTM(
            input_size=self.feature_dim,
            hidden_size=self.hidden_dim,
            num_layers=self.num_layers,
            batch_first=True,
            dropout=self.dropout if self.num_layers > 1 else 0
        )

        self.fc = nn.Sequential(
            nn.Linear(self.hidden_dim, self.hidden_dim),
            nn.ReLU(),
            nn.Dropout(self.dropout),
            nn.Linear(self.hidden_dim, self.output_dim)
        )

    def _preprocess_data(self, x):
        """预处理数据：处理 NaN 和归一化"""
        # 1. 将 NaN 替换为 0（或者用前向填充）
        x = torch.where(torch.isnan(x), torch.zeros_like(x), x)
        x = torch.where(torch.isinf(x), torch.zeros_like(x), x)

        # 2. 裁剪异常值
        x = torch.clamp(x, min=-1000, max=1000)

        return x

    def forward(self, batch):
        """
        Args:
            batch: dict, 包含输入数据
                - 'X': (batch_size, input_window, num_nodes, feature_dim)
        Returns:
            torch.Tensor: (batch_size, output_window, num_nodes, output_dim)
        """
        x = batch['X']  # (B, T_in, N, F)
        batch_size, seq_len, num_nodes, feature_dim = x.shape

        # 预处理输入数据
        x = self._preprocess_data(x)

        # Reshape: (B*N, T_in, F)
        x = x.reshape(batch_size * num_nodes, seq_len, feature_dim)

        # 简单归一化：使用全局均值和标准差
        x_mean = x.mean()
        x_std = x.std() + 1e-8
        x_normalized = (x - x_mean) / x_std

        # Encode
        output, (h_n, c_n) = self.encoder(x_normalized)

        # Decode
        last_hidden = output[:, -1, :]  # (B*N, hidden_dim)
        pred_normalized = self.fc(last_hidden)  # (B*N, output_dim)

        # 反归一化
        pred = pred_normalized * x_std + x_mean

        # Reshape: (B, N, output_dim) -> (B, T_out, N, output_dim)
        pred = pred.reshape(batch_size, num_nodes, self.output_dim)
        pred = pred.unsqueeze(1).repeat(1, self.output_window, 1, 1)

        return pred

    def calculate_loss(self, batch):
        """计算损失函数"""
        y_true = batch['y']
        y_pred = self.predict(batch)

        # 预处理真实值
        y_true = self._preprocess_data(y_true)
        y_pred = self._preprocess_data(y_pred)

        # 创建mask，只计算非零值的损失
        mask = (y_true != 0).float()

        # 计算masked loss
        if mask.sum() > 0:
            loss = (F.l1_loss(y_pred, y_true, reduction='none') * mask).sum() / (mask.sum() + 1e-8)
        else:
            loss = F.l1_loss(y_pred, y_true)

        return loss

    def predict(self, batch):
        """预测函数"""
        return self.forward(batch)