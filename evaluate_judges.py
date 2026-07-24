import asyncio
import json
import csv
from datetime import datetime
from src.ollama_client import call_ollama

# 100 test tasks across different categories and complexity levels
TEST_TASKS = [
    # Simple / Low expected
    {"title": "Fix typo in README", "description": "Correct a spelling mistake in the documentation"},
    {"title": "Update button color", "description": "Change the submit button from blue to green"},
    {"title": "Add favicon", "description": "Add a small icon to the browser tab"},
    {"title": "Fix broken link", "description": "Update an outdated URL in the footer"},
    {"title": "Add placeholder text", "description": "Add placeholder text to the search input field"},
    {"title": "Change page title", "description": "Update the HTML title tag for the homepage"},
    {"title": "Add copyright notice", "description": "Add a copyright footer to all pages"},
    {"title": "Fix font size", "description": "Change the heading font size from 24px to 28px"},
    {"title": "Add loading spinner", "description": "Show a spinner while the page loads"},
    {"title": "Update contact email", "description": "Replace old email with new one in contact page"},
    {"title": "Add tooltip", "description": "Show a tooltip on hover for the help icon"},
    {"title": "Fix padding issue", "description": "Add 10px padding to the card component"},
    {"title": "Rename variable", "description": "Rename userId to user_id throughout the codebase"},
    {"title": "Add 404 page", "description": "Create a simple not found page"},
    {"title": "Fix console warning", "description": "Remove deprecated API call causing a warning"},
    {"title": "Update logo image", "description": "Replace old logo with new PNG file"},
    {"title": "Add alt text to images", "description": "Add accessibility alt text to all images"},
    {"title": "Fix date format", "description": "Change date display from MM/DD to DD/MM"},
    {"title": "Add back button", "description": "Add a back navigation button to detail pages"},
    {"title": "Fix mobile menu", "description": "The hamburger menu does not close after clicking"},

    # Medium expected
    {"title": "Add dark mode support", "description": "Implement toggle between light and dark themes"},
    {"title": "Build search functionality", "description": "Add search bar that filters a list of items"},
    {"title": "Add pagination", "description": "Implement page navigation for long lists"},
    {"title": "Create user profile page", "description": "Display user info, avatar, and activity"},
    {"title": "Add email notifications", "description": "Send email alerts when certain events occur"},
    {"title": "Implement form validation", "description": "Validate all fields before form submission"},
    {"title": "Add CSV export", "description": "Allow users to download table data as CSV"},
    {"title": "Create dashboard charts", "description": "Add bar and line charts to the analytics page"},
    {"title": "Add file upload", "description": "Allow users to upload images to their profile"},
    {"title": "Implement sorting", "description": "Add column sorting to the data table"},
    {"title": "Add password strength meter", "description": "Show visual indicator of password strength"},
    {"title": "Create notification system", "description": "Show in-app notifications for user actions"},
    {"title": "Add infinite scroll", "description": "Load more items as user scrolls down"},
    {"title": "Implement drag and drop", "description": "Allow reordering of items by dragging"},
    {"title": "Add multi-language support", "description": "Support English and Arabic languages"},
    {"title": "Create settings page", "description": "Allow users to update preferences and account info"},
    {"title": "Add social login", "description": "Allow login with Google and GitHub accounts"},
    {"title": "Implement caching", "description": "Cache API responses to improve performance"},
    {"title": "Add rate limiting", "description": "Limit API requests per user per minute"},
    {"title": "Create REST API for products", "description": "CRUD endpoints for product management"},

    # High expected
    {"title": "Build login system", "description": "Full authentication with JWT, refresh tokens, and session management"},
    {"title": "Implement two-factor authentication", "description": "Add TOTP-based 2FA with backup codes"},
    {"title": "Build real-time chat", "description": "WebSocket-based messaging with rooms and history"},
    {"title": "Create payment integration", "description": "Integrate Stripe for subscription billing"},
    {"title": "Build recommendation engine", "description": "Suggest items based on user behavior and history"},
    {"title": "Implement full-text search", "description": "Elasticsearch-based search across all content"},
    {"title": "Build CI/CD pipeline", "description": "Automated testing and deployment with GitHub Actions"},
    {"title": "Create microservices architecture", "description": "Split monolith into independent services"},
    {"title": "Implement data encryption", "description": "Encrypt sensitive fields at rest and in transit"},
    {"title": "Build analytics platform", "description": "Track and visualize user events and funnels"},
    {"title": "Create multi-tenant system", "description": "Support multiple organizations with data isolation"},
    {"title": "Build ML model serving", "description": "Deploy and serve machine learning models via API"},
    {"title": "Implement event sourcing", "description": "Store state changes as immutable event log"},
    {"title": "Create GraphQL API", "description": "Full GraphQL schema with resolvers and subscriptions"},
    {"title": "Build video streaming", "description": "HLS-based video upload, processing, and playback"},
    {"title": "Implement OAuth server", "description": "Build authorization server for third-party apps"},
    {"title": "Create audit logging system", "description": "Track all user actions with tamper-proof logs"},
    {"title": "Build distributed job queue", "description": "Background job processing with retries and priorities"},
    {"title": "Implement RBAC", "description": "Role-based access control with permissions inheritance"},
    {"title": "Create data warehouse ETL", "description": "Extract transform load pipeline for reporting"},

    # Ambiguous — could be low/medium/high
    {"title": "Optimize performance", "description": "Make the application faster"},
    {"title": "Fix bugs", "description": "Resolve open issues in the backlog"},
    {"title": "Improve UI", "description": "Make the interface look better"},
    {"title": "Add tests", "description": "Increase test coverage"},
    {"title": "Refactor code", "description": "Clean up and reorganize existing code"},
    {"title": "Update dependencies", "description": "Upgrade all packages to latest versions"},
    {"title": "Improve error handling", "description": "Better error messages and recovery"},
    {"title": "Add logging", "description": "Log important events in the system"},
    {"title": "Security audit", "description": "Review code for security vulnerabilities"},
    {"title": "Database optimization", "description": "Improve query performance"},
    {"title": "Mobile responsiveness", "description": "Make app work on mobile devices"},
    {"title": "Code review", "description": "Review recent pull requests"},
    {"title": "Write documentation", "description": "Document the codebase"},
    {"title": "Setup monitoring", "description": "Track system health and errors"},
    {"title": "Load testing", "description": "Test system under heavy traffic"},
    {"title": "API documentation", "description": "Document all API endpoints"},
    {"title": "Data migration", "description": "Move data to new schema"},
    {"title": "Performance monitoring", "description": "Add performance tracking"},
    {"title": "Accessibility improvements", "description": "Make app usable for people with disabilities"},
    {"title": "Backup system", "description": "Implement data backup strategy"},

    # Mixed domain tasks
    {"title": "Compose a song", "description": "Write lyrics and melody for a short song"},
    {"title": "Plan a trip to Thailand", "description": "Create travel itinerary with flights and hotels"},
    {"title": "Write a blog post", "description": "Write about recent tech trends"},
    {"title": "Design a logo", "description": "Create a company logo concept"},
    {"title": "Write unit tests", "description": "Cover all edge cases for the auth module"},
    {"title": "Create onboarding flow", "description": "Guide new users through the app features"},
    {"title": "Build admin panel", "description": "Dashboard for managing users and content"},
    {"title": "Implement webhooks", "description": "Send HTTP callbacks for system events"},
    {"title": "Create email templates", "description": "Design HTML emails for notifications"},
    {"title": "Build reporting module", "description": "Generate PDF reports from data"},
    {"title": "Add cookie consent", "description": "GDPR cookie consent banner"},
    {"title": "Implement A/B testing", "description": "Test two versions of a feature"},
    {"title": "Create style guide", "description": "Document design tokens and components"},
    {"title": "Build onboarding wizard", "description": "Multi-step setup flow for new users"},
    {"title": "Add keyboard shortcuts", "description": "Power user keyboard navigation"},
    {"title": "Implement undo/redo", "description": "Allow users to undo recent actions"},
    {"title": "Build plugin system", "description": "Allow third-party extensions"},
    {"title": "Create API gateway", "description": "Centralized API routing and auth"},
    {"title": "Implement SSO", "description": "Single sign-on with SAML and OIDC"},
    {"title": "Build data export", "description": "Export all user data in multiple formats"},
]
MODELS = {
    "low"    : "llama3.2:latest",
    "medium" : "qwen3:8b",
    "high"   : "gemma3:12b",
}

async def judge_complexity(title, description, model):
    prompt = (
        "You are a project manager estimating task complexity.\n\n"
        "Task: " + title + "\n"
        "Description: " + (description if description else "No description") + "\n\n"
        "Classify this task complexity as exactly one word: low, medium, or high\n\n"
        "Rules:\n"
        "- low    : simple, single step, quick to complete\n"
        "- medium : multiple steps, moderate effort required\n"
        "- high   : complex, many dependencies, significant effort\n\n"
        "Reply with only one word:"
    )
    result = await call_ollama(prompt, complexity=model)
    word = result.strip().lower().split()[0] if result.strip() else "medium"
    if word not in ["low", "medium", "high"]:
        word = "medium"
    return word


async def run_evaluation():
    print("=" * 60)
    print("OPENCLAW JUDGE EVALUATION")
    print("Testing 100 tasks across 3 model sizes")
    print("=" * 60)

    all_results = []

    for judge_tier, model_name in MODELS.items():
        print("\n" + "=" * 60)
        print("JUDGE: " + judge_tier.upper() + " (" + model_name + ")")
        print("=" * 60)

        low_count    = 0
        medium_count = 0
        high_count   = 0
        task_results = []

        for i, task in enumerate(TEST_TASKS):
            complexity = await judge_complexity(
                task["title"],
                task["description"],
                judge_tier
            )

            if complexity == "low":
                low_count += 1
            elif complexity == "medium":
                medium_count += 1
            else:
                high_count += 1

            task_results.append({
                "task_number" : i + 1,
                "title"       : task["title"],
                "description" : task["description"],
                "judge_tier"  : judge_tier,
                "model"       : model_name,
                "complexity"  : complexity,
            })

            print(str(i + 1).rjust(3) + ". [" + complexity.upper().ljust(6) + "] " + task["title"])

        all_results.extend(task_results)

        print("\nSummary for " + judge_tier.upper() + " judge:")
        print("  Low    : " + str(low_count) + " tasks")
        print("  Medium : " + str(medium_count) + " tasks")
        print("  High   : " + str(high_count) + " tasks")

    # save results to CSV
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    csv_file  = "judge_evaluation_" + timestamp + ".csv"

    with open(csv_file, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=[
            "task_number", "title", "description",
            "judge_tier", "model", "complexity"
        ])
        writer.writeheader()
        writer.writerows(all_results)

    print("\n" + "=" * 60)
    print("FULL COMPARISON")
    print("=" * 60)
    print("Task".ljust(45) + "LOW".ljust(10) + "MEDIUM".ljust(10) + "HIGH")
    print("-" * 75)

    for i, task in enumerate(TEST_TASKS):
        ratings = {
            r["judge_tier"]: r["complexity"]
            for r in all_results
            if r["task_number"] == i + 1
        }
        low_r    = ratings.get("low", "?")
        medium_r = ratings.get("medium", "?")
        high_r   = ratings.get("high", "?")
        agree    = " AGREE" if low_r == medium_r == high_r else ""
        print(task["title"][:44].ljust(45) + low_r.ljust(10) + medium_r.ljust(10) + high_r + agree)

    print("\nResults saved to: " + csv_file)
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(run_evaluation())