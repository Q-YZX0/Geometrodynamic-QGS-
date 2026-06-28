import os
import torch
import torch.nn as nn
import torch.optim as optim
import torch.nn.functional as F

# --- 1. CAPAS DE ATENCIÓN GEOMÉTRICA ---
class QGSGeodesicAttention(nn.Module):
    def __init__(self, embed_dim, eta=0.1, delta=0.01):
        super().__init__()
        self.embed_dim = embed_dim
        self.eta = eta
        self.delta = delta
        self.phase_projection = nn.Linear(embed_dim, embed_dim)
        self.W = None

    def forward(self, x):
        b, n, d = x.shape
        thetas = torch.tanh(self.phase_projection(x)) * torch.pi
        if self.W is None or self.W.shape[1] != n or self.W.shape[0] != b:
            self.W = torch.ones(b, n, n, device=x.device) * 0.5
        theta_i = thetas.unsqueeze(2); theta_j = thetas.unsqueeze(1)
        diff_fase = (theta_j - theta_i).mean(dim=-1)
        with torch.no_grad():
            self.W = torch.clamp(self.W + ((torch.cos(diff_fase) + 1.0) * self.eta) - (self.delta * self.W), 0.0, 1.0)
        C_FS = torch.clamp(1.0 - torch.abs(torch.mean(torch.exp(1j * thetas), dim=1, keepdim=True)), min=0.0)
        return torch.bmm(torch.softmax(diff_fase * self.W * (1.0 - C_FS).mean(dim=-1, keepdim=True), dim=-1), x)

class QGSBlock(nn.Module):
    def __init__(self, embed_dim):
        super().__init__()
        self.attn = QGSGeodesicAttention(embed_dim=embed_dim)
        self.ln1 = nn.LayerNorm(embed_dim)
        self.ffn = nn.Sequential(nn.Linear(embed_dim, 4*embed_dim), nn.GELU(), nn.Linear(4*embed_dim, embed_dim))
        self.ln2 = nn.LayerNorm(embed_dim)
    def forward(self, x):
        x = x + self.attn(self.ln1(x))
        x = x + self.ffn(self.ln2(x))
        return x

class QGSLanguageModel(nn.Module):
    def __init__(self, vocab_size, embed_dim, num_layers=3):
        super().__init__()
        self.embedding = nn.Embedding(vocab_size, embed_dim)
        self.blocks = nn.Sequential(*[QGSBlock(embed_dim) for _ in range(num_layers)])
        self.ln_f = nn.LayerNorm(embed_dim)
        self.lm_head = nn.Linear(embed_dim, vocab_size)
    def forward(self, idx):
        return self.lm_head(self.ln_f(self.blocks(self.embedding(idx))))
    def generar(self, idx, max_new_tokens, temperature=0.6):
        for _ in range(max_new_tokens):
            logits = self(idx[:, -256:])[:, -1, :] / temperature
            idx = torch.cat((idx, torch.multinomial(F.softmax(logits, dim=-1), 1)), dim=1)
        return idx

# --- 2. CONFIGURACIÓN Y ENTRENAMIENTO ---
def main():
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    ruta_texto = "C:\\Users\\PC\\Desktop\\Geometrodinamica\\text_entrenamiento.txt"
    ruta_modelo = "C:\\Users\\PC\\Desktop\\Geometrodinamica\\modelo_qgs_total.pth"
    
    with open(ruta_texto, "r", encoding="utf-8") as f: text = f.read()
    chars = sorted(list(set(text))); vocab_size = len(chars)
    char_to_int = {ch: i for i, ch in enumerate(chars)}; int_to_char = {i: ch for i, ch in enumerate(chars)}
    data = torch.tensor([char_to_int[c] for c in text], dtype=torch.long)

    model = QGSLanguageModel(vocab_size, 128, 3).to(device)
    if os.path.exists(ruta_modelo):
        print("🧠 Cargando pesos previos...", flush=True)
        model.load_state_dict(torch.load(ruta_modelo)['model_state_dict'])

    optimizer = optim.AdamW(model.parameters(), lr=0.001)
    
    print("🚀 Entrenando...", flush=True)
    model.train()
    for step in range(50000): # Puedes ajustar esto a 20k, 50k...
        ix = torch.randint(0, len(data) - 64, (4,))
        x = torch.stack([data[i:i+64] for i in ix]).to(device)
        y = torch.stack([data[i+1:i+64+1] for i in ix]).to(device)
        loss = F.cross_entropy(model(x).view(-1, vocab_size), y.view(-1))
        optimizer.zero_grad(); loss.backward(); optimizer.step()
        if step % 2000 == 0: print(f"Paso {step} | Loss: {loss.item():.4f}", flush=True)

    torch.save({'model_state_dict': model.state_dict(), 'chars': chars, 'char_to_int': char_to_int, 'int_to_char': int_to_char}, ruta_modelo)
    
    model.eval()
    print("\n📝 Generando:", "".join([int_to_char[i.item()] for i in model.generar(torch.tensor([[char_to_int['e']]], device=device), 150)[0]]))

if __name__ == "__main__":
    main()