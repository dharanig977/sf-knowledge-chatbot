"""
ask.py - chat with the knowledge base from the terminal (no browser needed).

Run:   python -m scripts.ask
       python -m scripts.ask --directory "Payroll"
       python -m scripts.ask --question "When is payday?"

Great for testing the RAG pipeline on its own, before the web UI.
Type 'reset' to clear memory, 'exit' to quit.
"""
import argparse

from app.rag import KnowledgeChatbot


def show(result: dict) -> None:
    print(f"\n🤖 {result['answer']}\n")
    if result["standalone_question"]:
        print(f"   (searched for: {result['standalone_question']})")
    for s in result["sources"]:
        print(f"   📄 {s['article_id']}  {s['title']}  [{s['directory']}]  score={s['score']}")
    print()


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--question", "-q")
    p.add_argument("--directory", "-d", help='e.g. "Payroll" (limits the search to one directory)')
    args = p.parse_args()

    bot = KnowledgeChatbot()
    if args.question:
        show(bot.ask(args.question, directory=args.directory))
        return

    print("💬 SF Learning Hub Assistant. Type 'reset' to clear memory, 'exit' to quit.\n")
    while True:
        q = input("You: ").strip()
        if q.lower() in ("exit", "quit"):
            break
        if q.lower() == "reset":
            bot.reset("default")
            print("🧹 Memory cleared.\n")
            continue
        if q:
            show(bot.ask(q, directory=args.directory))


if __name__ == "__main__":
    main()
