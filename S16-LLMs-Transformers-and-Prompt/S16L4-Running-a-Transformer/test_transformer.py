"""Fast, offline tests: a tiny randomly initialised Llama-style model (no download) checks the code paths."""
import torch
from transformers import LlamaConfig, LlamaForCausalLM

import attention
import generate_step_by_step as gen


def tiny():
    torch.manual_seed(0)
    cfg = LlamaConfig(vocab_size=50, hidden_size=32, intermediate_size=64, num_hidden_layers=2, num_attention_heads=4,
                      num_key_value_heads=2, max_position_embeddings=64)
    cfg._attn_implementation = "eager"
    return LlamaForCausalLM(cfg).eval()


def test_manual_greedy_loop_equals_generate():
    m = tiny()
    ids = torch.tensor([[1, 5, 7, 9]])
    mine, picked = gen.greedy_loop(m, ids, 6)
    ref = m.generate(ids, attention_mask=torch.ones_like(ids), max_new_tokens=6, do_sample=False, pad_token_id=0)
    assert mine.tolist() == ref.tolist() and len(picked) == 6 and all(0 < p <= 1 for _, p in picked)


def test_attention_is_causal_and_rows_sum_to_one():
    m = tiny()
    with torch.no_grad():
        out = m(torch.tensor([[1, 2, 3, 4, 5]]), output_attentions=True)
    assert attention.is_causal(out.attentions)
    assert torch.allclose(out.attentions[0][0].sum(-1), torch.ones(4, 5), atol=1e-5)


def test_heads_linking_finds_the_max():
    m = tiny()
    with torch.no_grad():
        out = m(torch.tensor([[1, 2, 3, 4, 5]]), output_attentions=True)
    best = attention.heads_linking(out.attentions, 4, 1)
    lyr, h, w = best[0]
    assert abs(float(out.attentions[lyr][0, h, 4, 1]) - w) < 0.01 and w >= best[1][2]


def test_strongest_lists_three_tokens():
    m = tiny()
    with torch.no_grad():
        out = m(torch.tensor([[1, 2, 3, 4, 5]]), output_attentions=True)
    top = attention.strongest(list("abcde"), out.attentions, query=4, layer=1)
    assert len(top) == 3 and top[0][1] >= top[1][1]
