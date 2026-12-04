import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.utils.data import DataLoader, random_split
from torchvision import datasets, transforms

class OneHiddenMLP(nn.Module):
    def __init__(self):
        super().__init__()
        self.fc1 = nn.Linear(28 * 28, 500)
        self.fc2 = nn.Linear(500, 10)

    def forward(self, x):
        x = x.view(x.size(0), -1)
        x = F.relu(self.fc1(x))
        return self.fc2(x)

def run_epoch(model, loader, device, optimizer=None,
              use_float_loss=False, b=0.0):  # optimizer=None: Validation
    train = optimizer is not None
    model.train() if train else model.eval()

    total_ce = 0.0
    correct = 0
    total = 0

    for x, y in loader:
        x, y = x.to(device), y.to(device)

        with torch.set_grad_enabled(train):
            logits = model(x)
            ce = F.cross_entropy(logits, y, reduction="mean")

            if train:
                if use_float_loss:
                    loss = torch.abs(ce - b) + b
                else:
                    loss = ce

                optimizer.zero_grad()
                loss.backward()
                optimizer.step()

        total_ce += ce.item() * x.size(0)
        pred = logits.argmax(dim=1)
        correct += (pred == y).sum().item()
        total += y.numel()

    avg_ce = total_ce / total
    error = 1.0 - correct / total
    return avg_ce, error

def main():
    torch.manual_seed(0)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    transform = transforms.ToTensor()
    full_train = datasets.MNIST(
        root="./data", train=True, download=True, transform=transform
    )

    train_size = int(0.8 * len(full_train))
    val_size = len(full_train) - train_size
    train_set, val_set = random_split(
        full_train, [train_size, val_size],
        generator=torch.Generator().manual_seed(0)
    )

    train_loader = DataLoader(train_set, batch_size=128, shuffle=True, num_workers=0)
    val_loader   = DataLoader(val_set,   batch_size=256, shuffle=False, num_workers=0)

    xb, yb = next(iter(train_loader))
    print("batch shape:", xb.shape, yb.shape, xb.dtype, yb.dtype)

    model = OneHiddenMLP().to(device)
    optimizer = torch.optim.SGD(model.parameters(), lr=0.1, momentum=0.9)

    history_q52 = []
    for epoch in range(1, 501):
        train_ce, train_err = run_epoch(
            model, train_loader, device,
            optimizer=optimizer, use_float_loss=False
        )
        val_ce, val_err = run_epoch(
            model, val_loader, device, optimizer=None
        )
        history_q52.append((train_ce, train_err, val_ce, val_err))

        if epoch % 10 == 0 or epoch == 1:
            print(f"[Q5.2] Epoch {epoch:03d} | "
                  f"train CE {train_ce:.4f}, train err {train_err:.4f} | "
                  f"val CE {val_ce:.4f}, val err {val_err:.4f}")

    b_list = [i / 100 for i in range(0, 21)]
    # b_list = [i / 100 for i in range(3, 4)]
    best_b, best_val_err, best_history = None, float("inf"), None

    for b in b_list:
        model = OneHiddenMLP().to(device)
        optimizer = torch.optim.SGD(model.parameters(), lr=0.1, momentum=0.9)

        history = []
        for epoch in range(1, 501):
            train_ce, train_err = run_epoch(
                model, train_loader, device,
                optimizer=optimizer, use_float_loss=True, b=b
            )
            val_ce, val_err = run_epoch(
                model, val_loader, device, optimizer=None
            )
            history.append((train_ce, train_err, val_ce, val_err))

            # if epoch % 10 == 0 or epoch == 1:
            #     print(f"[Q5.3] Epoch {epoch:03d} | "
            #           f"train CE {train_ce:.4f}, train err {train_err:.4f} | "
            #           f"val CE {val_ce:.4f}, val err {val_err:.4f}")

        final_val_err = history[-1][3]
        if final_val_err < best_val_err:
            best_val_err, best_b, best_history = final_val_err, b, history

        print(f"[Q5.3] b={b:.2f} | train err {history[-1][1]:.4f} | final val err {final_val_err:.4f}")

    print("best b =", best_b, "best val err =", best_val_err)


if __name__ == "__main__":
    main()
