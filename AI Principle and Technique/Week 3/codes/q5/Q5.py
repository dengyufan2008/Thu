import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.utils.data import DataLoader, random_split
from torchvision import datasets, transforms

class SimpleCNN(nn.Module):
    def __init__(self):
        super().__init__()
        # Conv2d
        self.conv1 = nn.Conv2d(in_channels=1, out_channels=16, kernel_size=5, stride=1, padding=2)
        # ReLU
        self.relu1 = nn.ReLU()
        # MaxPool2d
        self.pool1 = nn.MaxPool2d(kernel_size=2, stride=2, padding=0, dilation=1, ceil_mode=False)
        # Conv2d
        self.conv2 = nn.Conv2d(in_channels=16, out_channels=32, kernel_size=5, stride=1, padding=2)
        # ReLU
        self.relu2 = nn.ReLU()
        # MaxPool2d
        self.pool2 = nn.MaxPool2d(kernel_size=2, stride=2, padding=0, dilation=1, ceil_mode=False)
        # Flatten
        self.flatten = nn.Flatten()
        # Linear
        self.fc = nn.Linear(32 * 7 * 7, 10)

    def forward(self, x):
        x = self.conv1(x)
        x = self.relu1(x)
        x = self.pool1(x)
        
        x = self.conv2(x)
        x = self.relu2(x)
        x = self.pool2(x)
        
        x = self.flatten(x)
        x = self.fc(x)
        return x

def run_epoch(model, loader, device, optimizer=None):
    train = optimizer is not None
    model.train() if train else model.eval()

    total_loss = 0.0
    correct = 0
    total = 0

    for x, y in loader:
        x, y = x.to(device), y.to(device)

        with torch.set_grad_enabled(train):
            logits = model(x)
            loss = F.cross_entropy(logits, y)

            if train:
                optimizer.zero_grad()
                loss.backward()
                optimizer.step()

        total_loss += loss.item() * x.size(0)
        pred = logits.argmax(dim=1)
        correct += (pred == y).sum().item()
        total += y.numel()

    avg_loss = total_loss / total
    error = 1.0 - correct / total
    return avg_loss, error

def main():
    torch.manual_seed(0)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Using device: {device}")

    transform = transforms.ToTensor()
    full_train = datasets.MNIST(root="./data", train=True, download=True, transform=transform)
    
    train_size = int(0.8 * len(full_train))
    val_size = len(full_train) - train_size
    train_set, val_set = random_split(
        full_train, [train_size, val_size],
        generator=torch.Generator().manual_seed(0)
    )

    train_loader = DataLoader(train_set, batch_size=128, shuffle=True, num_workers=0)
    val_loader = DataLoader(val_set, batch_size=256, shuffle=False, num_workers=0)

    model = SimpleCNN().to(device)
    
    num_params = sum(p.numel() for p in model.parameters() if p.requires_grad)
    print(f"CNN #Parameters: {num_params}")
    
    optimizer = torch.optim.SGD(model.parameters(), lr=0.1, momentum=0.9)

    history_cnn = []
    
    print("Start training CNN...")
    for epoch in range(1, 501):
        train_loss, train_err = run_epoch(model, train_loader, device, optimizer=optimizer)
        val_loss, val_err = run_epoch(model, val_loader, device, optimizer=None)
        
        history_cnn.append((train_loss, train_err, val_loss, val_err))

        if epoch % 10 == 0 or epoch == 1:
            print(f"Epoch {epoch:03d} | "
                  f"Train Loss {train_loss:.4f}, Train Err {train_err:.4f} | "
                  f"Val Loss {val_loss:.4f}, Val Err {val_err:.4f}")

if __name__ == "__main__":
    main()
