"""Store or recall a reviewed Shopkeeper development lesson."""

import argparse
import asyncio

from fastapi import HTTPException

from development_evidence import CHECKPOINT, COMMIT, DATASET, EXPLANATION, checkpoint_verified


async def sync(args):
    from app import (
        DevelopmentLesson, SearchType, _cloud_recall, cloud_key, cloud_url,
        cognee, format_development_lesson, save_development_lesson,
    )

    if bool(cloud_url) != bool(cloud_key):
        raise SystemExit("Set both COGNEE_SERVICE_URL and COGNEE_API_KEY for cloud mode.")

    if args.recall:
        if cloud_url:
            result = await _cloud_recall(args.recall, datasets=[DATASET])
        else:
            matches = await cognee.recall(
                args.recall, datasets=[DATASET], query_type=SearchType.CHUNKS,
                auto_route=False, top_k=4,
            )
            result = "\n\n".join(item.text for item in matches)
        if not result.strip():
            raise SystemExit("No matching development lessons.")
        print(result)
        return

    lesson = DevelopmentLesson(
        commit=COMMIT, checkpoint=CHECKPOINT, summary=EXPLANATION,
        reason="Keep a diagnosis grounded in stored evidence.",
        verification="The reviewed development decision calls for checking empty memory and source context.",
    )
    if args.dry_run:
        if not await asyncio.to_thread(checkpoint_verified, COMMIT, CHECKPOINT):
            raise SystemExit("Entire could not verify the checkpoint and commit.")
        print(format_development_lesson(lesson))
        return

    try:
        result = await save_development_lesson(lesson)
    except HTTPException as error:
        raise SystemExit(error.detail) from None
    status = "Already saved" if result["already_saved"] else "Saved"
    print(f"{status} {CHECKPOINT} in Cognee dataset {DATASET}.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkpoint", nargs="?", choices=[CHECKPOINT])
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--dry-run", action="store_true")
    modes.add_argument("--recall", metavar="QUESTION")
    args = parser.parse_args()
    if bool(args.checkpoint) == bool(args.recall):
        parser.error("Provide a reviewed checkpoint ID or use --recall QUESTION.")
    asyncio.run(sync(args))


if __name__ == "__main__":
    main()
