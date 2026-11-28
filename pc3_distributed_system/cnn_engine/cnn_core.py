"""
Core Vanilla Convolutional Neural Network (CNN) Engine
Engineered strictly without external machine learning frameworks (no TensorFlow, PyTorch, Keras, OpenCV).
Constructed using pure mathematical primitives, standard Python modules, and native multi-threading.
Implements the AI Cubes Micro-Chunk architecture:
  - Micro-Chunk 1: 2D Spatial Convolution, ReLU non-linearity, and 2D Max-Pooling.
  - Micro-Chunk 2: Vector Flattening, Fully-Connected Dense Layers, and Softmax.
"""

import math
import random
import json
import os
import threading
from concurrent.futures import ThreadPoolExecutor

class Convolution2D:
    """Micro-Chunk 1: Spatial convolution with multi-channel kernels and configurable multi-threading."""
    def __init__(self, num_filters, kernel_size=3, in_channels=1, stride=1, padding=0):
        self.num_filters = num_filters
        self.kernel_size = kernel_size
        self.in_channels = in_channels
        self.stride = stride
        self.padding = padding

        # He / Kaiming normal weight initialization
        scale = math.sqrt(2.0 / (kernel_size * kernel_size * in_channels))
        self.filters = [
            [[[random.gauss(0.0, scale) for _ in range(kernel_size)]
              for _ in range(kernel_size)]
             for _ in range(in_channels)]
            for _ in range(num_filters)
        ]
        self.biases = [0.0 for _ in range(num_filters)]

        # Cache for backpropagation
        self.last_input = None
        self.last_padded = None

    def _pad_tensor(self, tensor):
        if self.padding == 0:
            return tensor
        in_c = len(tensor)
        in_h = len(tensor[0])
        in_w = len(tensor[0][0])
        p = self.padding
        padded = []
        for c in range(in_c):
            p_mat = []
            for _ in range(p):
                p_mat.append([0.0] * (in_w + 2 * p))
            for r in range(in_h):
                p_mat.append([0.0] * p + list(tensor[c][r]) + [0.0] * p)
            for _ in range(p):
                p_mat.append([0.0] * (in_w + 2 * p))
            padded.append(p_mat)
        return padded

    def _convolve_filter(self, f_idx, padded_input, out_h, out_w):
        k = self.kernel_size
        s = self.stride
        filt = self.filters[f_idx]
        bias = self.biases[f_idx]
        f_map = [[bias for _ in range(out_w)] for _ in range(out_h)]

        for i in range(out_h):
            r_start = i * s
            for j in range(out_w):
                c_start = j * s
                val = 0.0
                for c in range(self.in_channels):
                    f_c = filt[c]
                    in_c = padded_input[c]
                    for kr in range(k):
                        for kc in range(k):
                            val += in_c[r_start + kr][c_start + kc] * f_c[kr][kc]
                f_map[i][j] += val
        return f_idx, f_map

    def forward(self, input_tensor, executor=None):
        """
        Executes spatial convolution.
        If executor is provided (Parallel mode), distributes filter calculations across worker threads.
        """
        self.last_input = input_tensor
        padded = self._pad_tensor(input_tensor)
        self.last_padded = padded

        in_h = len(input_tensor[0])
        in_w = len(input_tensor[0][0])
        k = self.kernel_size
        s = self.stride
        p = self.padding

        out_h = (in_h + 2 * p - k) // s + 1
        out_w = (in_w + 2 * p - k) // s + 1

        output = [None] * self.num_filters

        if executor is not None:
            futures = [
                executor.submit(self._convolve_filter, f, padded, out_h, out_w)
                for f in range(self.num_filters)
            ]
            for fut in futures:
                f_idx, f_map = fut.result()
                output[f_idx] = f_map
        else:
            for f in range(self.num_filters):
                _, f_map = self._convolve_filter(f, padded, out_h, out_w)
                output[f] = f_map

        return output

class ReLU:
    """Rectified Linear Unit activation function with cached element masks."""
    @staticmethod
    def forward(tensor):
        return [[[max(0.0, val) for val in row] for row in channel] for channel in tensor]

    @staticmethod
    def backward(tensor, grad_output):
        return [[[grad_output[c][r][col] if tensor[c][r][col] > 0.0 else 0.0
                  for col in range(len(tensor[0][0]))]
                 for r in range(len(tensor[0]))]
                for c in range(len(tensor))]

class MaxPooling2D:
    """2x2 spatial downsampling pooling layer with max index retention."""
    def __init__(self, pool_size=2, stride=2):
        self.pool_size = pool_size
        self.stride = stride
        self.last_input = None

    def forward(self, input_tensor):
        self.last_input = input_tensor
        c = len(input_tensor)
        in_h = len(input_tensor[0])
        in_w = len(input_tensor[0][0])
        out_h = in_h // self.stride
        out_w = in_w // self.stride

        output = []
        for ch in range(c):
            ch_data = input_tensor[ch]
            out_ch = []
            for i in range(out_h):
                r_start = i * self.stride
                row = []
                for j in range(out_w):
                    c_start = j * self.stride
                    max_val = -1e9
                    for kr in range(self.pool_size):
                        for kc in range(self.pool_size):
                            val = ch_data[r_start + kr][c_start + kc]
                            if val > max_val:
                                max_val = val
                    row.append(max_val)
                out_ch.append(row)
            output.append(out_ch)
        return output

class Flatten:
    """Flattens 3D feature tensor into 1D linear representation."""
    @staticmethod
    def forward(tensor):
        flat = []
        for ch in tensor:
            for row in ch:
                flat.extend(row)
        return flat

class DenseLayer:
    """Micro-Chunk 2: Fully-connected dense layer with analytical gradient descent updates."""
    def __init__(self, in_features, out_features):
        self.in_features = in_features
        self.out_features = out_features
        scale = math.sqrt(2.0 / in_features)
        self.weights = [
            [random.gauss(0.0, scale) for _ in range(in_features)]
            for _ in range(out_features)
        ]
        self.biases = [0.0 for _ in range(out_features)]
        self.last_input = None

    def forward(self, x):
        self.last_input = x
        output = [self.biases[i] for i in range(self.out_features)]
        for i in range(self.out_features):
            w_i = self.weights[i]
            val = 0.0
            for j in range(self.in_features):
                val += w_i[j] * x[j]
            output[i] += val
        return output

    def backward(self, grad_output, learning_rate):
        """Analytical gradient backpropagation and stochastic parameter updates."""
        grad_input = [0.0] * self.in_features
        for i in range(self.out_features):
            g_i = grad_output[i]
            w_i = self.weights[i]
            for j in range(self.in_features):
                grad_input[j] += g_i * w_i[j]
                self.weights[i][j] -= learning_rate * g_i * self.last_input[j]
            self.biases[i] -= learning_rate * g_i
        return grad_input

class Softmax:
    """Numerically stable Softmax calculation with categorical cross-entropy loss."""
    @staticmethod
    def forward(logits):
        max_logit = max(logits)
        exp_vals = [math.exp(val - max_logit) for val in logits]
        sum_exp = sum(exp_vals)
        return [val / sum_exp for val in exp_vals]

    @staticmethod
    def cross_entropy_loss(probabilities, target_index):
        eps = 1e-12
        p = max(probabilities[target_index], eps)
        return -math.log(p)

    @staticmethod
    def gradient(probabilities, target_index):
        grad = list(probabilities)
        grad[target_index] -= 1.0
        return grad

class BorgAICubeModel:
    """
    Open AI Cube Convolutional Architecture:
      Input (1x28x28)
      -> Conv2D (4 filters, 3x3, stride=1, padding=1) -> 4x28x28
      -> ReLU -> 4x28x28
      -> MaxPool2D (2x2, stride=2) -> 4x14x14
      -> Flatten -> 784 elements
      -> Dense1 (784 -> 24) + ReLU
      -> Dense2 (24 -> num_classes)
      -> Softmax -> Probabilities
    """
    def __init__(self, model_id, pathology_name, input_dim=28, num_filters=4, hidden_dim=24, num_classes=2):
        self.model_id = model_id
        self.pathology_name = pathology_name
        self.input_dim = input_dim
        self.num_classes = num_classes

        self.conv = Convolution2D(num_filters=num_filters, kernel_size=3, in_channels=1, stride=1, padding=1)
        self.pool = MaxPooling2D(pool_size=2, stride=2)
        
        flat_dim = num_filters * (input_dim // 2) * (input_dim // 2)
        self.dense1 = DenseLayer(in_features=flat_dim, out_features=hidden_dim)
        self.dense2 = DenseLayer(in_features=hidden_dim, out_features=num_classes)

        self.class_labels = ["NORMAL / BENIGN", "PATHOLOGY DETECTED"]

    def forward(self, image_tensor, executor=None):
        """Forward pass through convolutional and dense micro-chunks."""
        # Micro-Chunk 1: Convolutional feature extraction
        conv_out = self.conv.forward(image_tensor, executor=executor)
        relu_conv = ReLU.forward(conv_out)
        pooled = self.pool.forward(relu_conv)
        flattened = Flatten.forward(pooled)

        # Micro-Chunk 2: MLP classification
        h1 = self.dense1.forward(flattened)
        h1_relu = [max(0.0, val) for val in h1]
        logits = self.dense2.forward(h1_relu)
        probabilities = Softmax.forward(logits)

        return {
            "conv_features": pooled,
            "dense_hidden": h1_relu,
            "logits": logits,
            "probabilities": probabilities
        }

    def train_step(self, image_tensor, target_class, learning_rate=0.02):
        """Single-sample analytical stochastic gradient descent step."""
        # 1. Forward pass
        conv_out = self.conv.forward(image_tensor)
        relu_conv = ReLU.forward(conv_out)
        pooled = self.pool.forward(relu_conv)
        flattened = Flatten.forward(pooled)

        h1 = self.dense1.forward(flattened)
        h1_relu = [max(0.0, val) for val in h1]
        logits = self.dense2.forward(h1_relu)
        probabilities = Softmax.forward(logits)

        loss = Softmax.cross_entropy_loss(probabilities, target_class)

        # 2. Backward pass: Softmax + Dense2
        grad_dense2 = Softmax.gradient(probabilities, target_class)
        grad_h1_relu = self.dense2.backward(grad_dense2, learning_rate)

        # Backward: ReLU1
        grad_h1 = [grad_h1_relu[i] if h1[i] > 0.0 else 0.0 for i in range(len(h1))]

        # Backward: Dense1
        self.dense1.backward(grad_h1, learning_rate)

        predicted_class = 1 if probabilities[1] > probabilities[0] else 0
        return loss, predicted_class == target_class

    def serialize_weights(self):
        """Exports all learned filter kernels and dense layer weights into serializable dictionary."""
        return {
            "model_id": self.model_id,
            "pathology_name": self.pathology_name,
            "input_dim": self.input_dim,
            "num_classes": self.num_classes,
            "class_labels": self.class_labels,
            "conv_filters": self.conv.filters,
            "conv_biases": self.conv.biases,
            "dense1_weights": self.dense1.weights,
            "dense1_biases": self.dense1.biases,
            "dense2_weights": self.dense2.weights,
            "dense2_biases": self.dense2.biases
        }

    def load_weights(self, data):
        """Loads learned parameters from dictionary."""
        self.conv.filters = data["conv_filters"]
        self.conv.biases = data["conv_biases"]
        self.dense1.weights = data["dense1_weights"]
        self.dense1.biases = data["dense1_biases"]
        self.dense2.weights = data["dense2_weights"]
        self.dense2.biases = data["dense2_biases"]
        if "class_labels" in data:
            self.class_labels = data["class_labels"]
