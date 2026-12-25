"""Peek at two public datasets without downloading them: the Alpaca instruction format and a preference dataset.

Streaming reads only the first rows over HTTPS. Check each dataset's license on its Hugging Face page before training on it.
"""
from datasets import load_dataset


def show(name: str, n: int = 1) -> None:
    ds = load_dataset(name, split="train", streaming=True)
    for row in ds.take(n):
        print(f"== {name}  columns: {list(row.keys())}")
        for k, v in row.items():
            text = v if isinstance(v, str) else repr(v)
            print(f"  {k}: {text[:110]}{'...' if len(text) > 110 else ''}")


if __name__ == "__main__":
    show("yahma/alpaca-cleaned")                 # instruction / input / output (classic instruction tuning)
    show("trl-lib/ultrafeedback_binarized")      # chosen / rejected conversations (preference tuning)
