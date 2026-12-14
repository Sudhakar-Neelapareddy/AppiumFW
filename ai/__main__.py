import argparse
import sys

from ai.configuration import AIConfig
from ai.provider import AIError, OpenAIProvider


def main():
    parser = argparse.ArgumentParser(description="AppiumFW AI foundation")
    parser.add_argument("command", choices=["check", "smoke"])
    args = parser.parse_args()
    try:
        config = AIConfig.load()
        if args.command == "check":
            print(f"AI configuration valid | enabled={config.enabled} | model={config.model}")
        else:
            result = OpenAIProvider(config).complete(
                "Reply with exactly AI_OK.", "Synthetic connectivity check."
            )
            if result != "AI_OK":
                raise AIError("Unexpected smoke response")
            print("AI connectivity verified")
        return 0
    except (AIError, ValueError, OSError) as error:
        print(f"AI check failed: {type(error).__name__}", file=sys.stderr)
        if isinstance(error, AIError):
            print(str(error), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
