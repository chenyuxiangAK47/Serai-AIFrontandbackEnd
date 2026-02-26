import argparse
import os
import time
from decimal import Decimal
from pathlib import Path
from typing import Dict, Any

import replicate
from replicate.exceptions import ReplicateError
import requests
import yaml
from dotenv import load_dotenv


MODEL_IDS: Dict[str, str] = {
    "schnell": "black-forest-labs/flux-schnell",
    "dev": "black-forest-labs/flux-dev",
}

COST_PER_IMAGE_USD: Dict[str, Decimal] = {
    # Approximate Replicate pricing as of 2026-02-26
    "schnell": Decimal("0.003"),
    "dev": Decimal("0.03"),
}


def load_env() -> None:
    """Load .env from this folder to pick up REPLICATE_API_TOKEN."""
    this_dir = Path(__file__).parent
    env_path = this_dir / ".env"
    # Load local .env explicitly, then fall back to default search
    if env_path.exists():
        load_dotenv(env_path, override=False)
    else:
        load_dotenv(override=False)


def load_prompts(prompts_path: Path) -> Dict[str, Dict[str, Any]]:
    with prompts_path.open("r", encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}
    if not isinstance(data, dict):
        raise ValueError("prompts.yaml must contain a mapping of prompt-id -> {label, prompt}.")
    return data


def estimate_cost(num_images: int, model_key: str) -> Decimal:
    price = COST_PER_IMAGE_USD.get(model_key)
    if price is None:
        return Decimal("0")
    return price * Decimal(num_images)


def download_image(url: str, out_path: Path) -> None:
    resp = requests.get(url, timeout=60)
    resp.raise_for_status()
    out_path.write_bytes(resp.content)


def run_generation(model_key: str, prompts_path: Path, output_dir: Path) -> None:
    if model_key not in MODEL_IDS:
        raise ValueError(f"Unsupported model '{model_key}'. Choose from: {', '.join(MODEL_IDS)}")

    load_env()
    api_token = os.getenv("REPLICATE_API_TOKEN")
    if not api_token:
        raise RuntimeError("REPLICATE_API_TOKEN is not set. Create .env from .env.example and fill your token.")

    prompts = load_prompts(prompts_path)
    if not prompts:
        raise RuntimeError(f"No prompts found in {prompts_path}")

    client = replicate.Client(api_token=api_token)

    model_id = MODEL_IDS[model_key]
    output_dir.mkdir(parents=True, exist_ok=True)

    total_images = 0

    for idx_prompt, (key, meta) in enumerate(prompts.items(), start=1):
        prompt_text = meta.get("prompt")
        if not prompt_text:
            print(f"[skip] {key}: missing 'prompt' field")
            continue

        print(f"\n=== Generating for {key} ({model_key}) ===")
        print(f"Prompt: {prompt_text}\n")

        # 为了避开低额度账户的限流，简单在每个请求之间加一点延时。
        # Replicate 文档提示 < $5 额度时大约 6 req/min，这里固定 sleep 12s。
        if idx_prompt > 1:
            time.sleep(12)

        # Minimal input; you can add more controls later (guidance_scale, seed, etc.)
        try:
            output = client.run(
                model_id,
                input={
                    "prompt": prompt_text,
                },
            )
        except ReplicateError as e:
            message = str(e)
            if "429" in message or "Request was throttled" in message:
                # 简单重试一次，稍微等久一点
                print("Hit rate limit, waiting 15s then retrying once...")
                time.sleep(15)
                output = client.run(
                    model_id,
                    input={
                        "prompt": prompt_text,
                    },
                )
            else:
                raise

        # Replicate image models usually return a list of URLs
        if isinstance(output, list):
            urls = output
        else:
            urls = [output]

        for idx, url in enumerate(urls, start=1):
            filename = f"{key.lower()}_{model_key}_{idx}.png"
            out_path = output_dir / filename
            print(f"Saving image {idx} for {key} to {out_path} ...")
            download_image(str(url), out_path)
            total_images += 1

    est_cost = estimate_cost(total_images, model_key)
    print("\n=== Summary ===")
    print(f"Model: {model_key} ({model_id})")
    print(f"Images generated: {total_images}")
    if est_cost:
        print(f"Approx. cost at current Replicate pricing: ~${est_cost:.4f} USD")
    else:
        print("Cost estimate not available for this model key.")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate test images with FLUX.1 via Replicate (P1–P6 prompts)."
    )
    parser.add_argument(
        "--model",
        choices=list(MODEL_IDS.keys()),
        default="schnell",
        help="Which FLUX.1 variant to use (default: %(default)s).",
    )
    parser.add_argument(
        "--prompts",
        type=str,
        default="prompts.yaml",
        help="Path to prompts YAML file (default: prompts.yaml in this folder).",
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default=None,
        help="Where to save generated images. Default: outputs/flux_<model> under this folder.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    this_dir = Path(__file__).parent

    prompts_path = Path(args.prompts)
    if not prompts_path.is_absolute():
        prompts_path = this_dir / prompts_path

    if args.output_dir:
        output_dir = Path(args.output_dir)
        if not output_dir.is_absolute():
            output_dir = this_dir / output_dir
    else:
        output_dir = this_dir / "outputs" / f"flux_{args.model}"

    run_generation(args.model, prompts_path, output_dir)


if __name__ == "__main__":
    main()

