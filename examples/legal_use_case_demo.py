#!/usr/bin/env python3
"""
Simple LegalMind use-case demo client.

Runs a query against the simplified endpoint:
  POST /query/usecase

Assumes documents are already uploaded/indexed in LightRAG.
"""

from __future__ import annotations

import argparse
import os
import sys
from typing import Any

import httpx


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run LegalMind use-case demo query")
    parser.add_argument(
        "--endpoint",
        default=os.getenv("LIGHTRAG_API_URL", "http://localhost:9621"),
        help="LightRAG server base URL",
    )
    parser.add_argument(
        "--query",
        required=True,
        help="Question to ask against uploaded documents",
    )
    parser.add_argument(
        "--top-k",
        type=int,
        default=20,
        help="Top-k entities/relations for retrieval",
    )
    parser.add_argument(
        "--chunk-top-k",
        type=int,
        default=20,
        help="Top-k chunks for retrieval",
    )
    parser.add_argument(
        "--include-chunk-content",
        action="store_true",
        help="Include chunk text content in returned references",
    )
    parser.add_argument(
        "--agentic-eval",
        action="store_true",
        help="Call /query/usecase/evaluate and print agentic evaluation block.",
    )
    parser.add_argument(
        "--groundedness-threshold",
        type=float,
        default=0.2,
        help="Groundedness threshold for compliance auditor when --agentic-eval is used.",
    )
    parser.add_argument(
        "--adversarial-count",
        type=int,
        default=2,
        help="Number of auto-generated adversarial follow-up questions when --agentic-eval is used.",
    )
    return parser.parse_args()


def print_result(result: dict[str, Any]) -> None:
    print("\nResponse:\n")
    print(result.get("response", ""))
    print("\nReferences:\n")
    refs = result.get("references") or []
    if not refs:
        print("No references returned.")
        return
    for ref in refs:
        print(f"- [{ref.get('reference_id', '?')}] {ref.get('file_path', 'unknown')}")

    evaluation = result.get("evaluation")
    if evaluation:
        print("\nAgentic Evaluation:\n")
        print(f"overall_passed: {evaluation.get('overall_passed')}")
        compliance = evaluation.get("compliance_auditor", {})
        shepardizer = evaluation.get("shepardizer", {})
        adversarial = evaluation.get("adversarial_lawyer", {})
        print(
            f"compliance_auditor: passed={compliance.get('passed')} "
            f"score={compliance.get('groundedness_score')} "
            f"threshold={compliance.get('threshold')}"
        )
        print(
            f"shepardizer: passed={shepardizer.get('passed')} "
            f"references_count={shepardizer.get('references_count')}"
        )
        print(
            f"adversarial_lawyer: passed={adversarial.get('passed')} "
            f"questions_run={adversarial.get('questions_run')}"
        )


def main() -> int:
    args = parse_args()
    endpoint = args.endpoint.rstrip("/")
    api_key = os.getenv("LIGHTRAG_API_KEY")

    payload = {
        "query": args.query,
        "top_k": args.top_k,
        "chunk_top_k": args.chunk_top_k,
        "include_chunk_content": args.include_chunk_content,
    }
    route = "/query/usecase"
    if args.agentic_eval:
        route = "/query/usecase/evaluate"
        payload["groundedness_threshold"] = args.groundedness_threshold
        payload["adversarial_count"] = args.adversarial_count

    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["X-API-Key"] = api_key

    try:
        with httpx.Client(timeout=300.0) as client:
            response = client.post(
                f"{endpoint}{route}",
                json=payload,
                headers=headers,
            )
            response.raise_for_status()
            print_result(response.json())
            return 0
    except httpx.HTTPStatusError as exc:
        print(f"HTTP error {exc.response.status_code}: {exc.response.text}", file=sys.stderr)
        return 1
    except Exception as exc:
        print(f"Request failed: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
