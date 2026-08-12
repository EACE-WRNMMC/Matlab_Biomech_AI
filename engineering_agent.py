#!/usr/bin/env python3

import argparse

from agent.planner import EngineeringAgent


def main():
    parser = argparse.ArgumentParser(
        description="Biomechanics Engineering AI Agent"
    )

    parser.add_argument(
        "request",
        nargs="+",
        help="Natural-language engineering request.",
    )

    args = parser.parse_args()

    request = " ".join(args.request)

    agent = EngineeringAgent()

    print(agent.explain(request))


if __name__ == "__main__":
    main()
