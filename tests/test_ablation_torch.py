import pytest
torch = pytest.importorskip("torch")
transformers = pytest.importorskip("transformers")
from transformers import LlamaConfig, LlamaForCausalLM
from tuturshift.ablation import directional_ablation, steering


def _tiny():
    cfg = LlamaConfig(vocab_size=100, hidden_size=32, intermediate_size=64, num_hidden_layers=3,
                      num_attention_heads=4, num_key_value_heads=4, max_position_embeddings=64)
    torch.manual_seed(0)
    return LlamaForCausalLM(cfg).eval()


def test_ablation_zeroes_component_and_restores_hooks():
    m = _tiny(); ids = torch.randint(0, 100, (2, 8)); r = torch.randn(32)
    base = m(ids, output_hidden_states=True).hidden_states[-1]
    with directional_ablation(m, r):
        hs = m(ids, output_hidden_states=True).hidden_states
    # the final hidden_states entry is after the final norm in HF; check an intermediate layer instead
    rn = r / r.norm()
    assert (hs[1] @ rn).abs().max() < 1e-4
    after = m(ids, output_hidden_states=True).hidden_states[-1]
    assert torch.allclose(base, after, atol=1e-6)      # hooks removed


def test_steering_changes_output_then_restores():
    m = _tiny(); ids = torch.randint(0, 100, (1, 6)); r = torch.randn(32)
    base = m(ids).logits
    with steering(m, r, layer=1, alpha=5.0):
        assert not torch.allclose(m(ids).logits, base)
    assert torch.allclose(m(ids).logits, base, atol=1e-6)
