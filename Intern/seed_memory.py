from vanna_setup import build_agent
from vanna.core.user import RequestContext

SEED_PAIRS = [
    ("How many patients do we have?", "SELECT COUNT(*) FROM patients"),
    ("Total revenue?", "SELECT SUM(total_amount) FROM invoices"),
]

def main():
    print("Building agent...")
    agent = build_agent()

    memory = agent.agent_memory
    ctx = RequestContext(user_id="default_user")

    print("Seeding memory...\n")

    for i, (q, sql) in enumerate(SEED_PAIRS, 1):
        memory.save_tool_usage(
            q,                    # ✅ question (IMPORTANT)
            "run_sql",            # tool_name
            {"sql": sql},         # args
            ctx                   # context
        )
        print(f"[{i}] {q}")

    print("\n✅ Memory seeded successfully!")

if __name__ == "__main__":
    main()