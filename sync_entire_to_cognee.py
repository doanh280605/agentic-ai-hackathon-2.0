"""Store or recall a reviewed Shopkeeper development lesson."""

import argparse
import asyncio

from development_evidence import CHECKPOINT, DATASET, development_evidence


async def sync(args):
    from app import _cloud_recall, _cloud_remember, cloud_key, cloud_url, cognee, SearchType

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

    evidence = development_evidence()
    if evidence["status"] != "live":
        raise SystemExit("Entire could not verify the checkpoint and commit.")
    note = (
        f'Shopkeeper development decision. Entire checkpoint {evidence["checkpoint_id"]}.\n'
        f'Commit {evidence["commit"]}. {evidence["entire_url"]}\n'
        f'Lesson: {evidence["explanation"]}'
    )
    if args.dry_run:
        print(note)
        return

    if cloud_url:
        await _cloud_remember(note, DATASET)
    else:
        await cognee.remember(note, dataset_name=DATASET, self_improvement=False)
    print(f"Saved {CHECKPOINT} in Cognee dataset {DATASET}.")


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
