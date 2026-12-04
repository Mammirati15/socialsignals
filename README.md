# SocialSignals

Find products people are actually talking about buying, before they show up in sales data.

Give SocialSignals a merchant category ("pet supplies") and it searches recent Bluesky posts, pulls out specific named products, scores how fast each post is picking up engagement, checks related Google Trends keywords, and returns the top 5 products a merchant should look at stocking, each with a tier and a reason.

## How it works

```mermaid
flowchart LR
    A[Category] --> B[expander.py<br/>Claude: hashtags + keywords]
    B --> C[bluesky.py<br/>search posts]
    B --> D[trends.py<br/>Google Trends direction]
    C --> E[filter.py<br/>Claude: named product?]
    E --> F[processor.py<br/>dedup + velocity]
    F --> G[qualifier.py<br/>Claude: rank top 5]
    D --> G
    G --> H[display.py<br/>Streamlit UI]
```

| Step | File | What it does |
|---|---|---|
| Expand | `src/expander.py` | Claude turns the category into 5 hashtags and 10 buyer-intent keywords |
| Search | `src/bluesky.py` | Queries the Bluesky AT Protocol search API for each term |
| Trends | `src/trends.py` | Compares the last 7 days of Google Trends interest to the 7 before: climbing or flat |
| Filter | `src/filter.py` | Claude classifies each post: does it name a specific product or brand relevant to the category? Generic mentions ("dog food") are rejected |
| Score | `src/processor.py` | Deduplicates and computes velocity: (likes + replies) per hour since posting |
| Rank | `src/qualifier.py` | Claude ranks the products using velocity, sentiment and trend direction, and tiers them: run it now, great, good |

### Structured output from Claude

Every Claude call goes through `src/llm.py`, which forces the model to answer through a tool with a JSON schema (`tool_choice`). Responses come back as validated dicts, not free text that needs cleaning up. A missing tool call or a response cut off at `max_tokens` raises `LLMError` instead of failing silently. In the filter step, one bad post is logged and skipped, but if every classification fails the pipeline stops with an error.

The model defaults to `claude-sonnet-5-5` and can be changed with the `SOCIALSIGNALS_MODEL` environment variable.

## Run it locally

```bash
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
```

Create a `.env` file (gitignored):

```
ANTHROPIC_API_KEY=...
BLUESKY_HANDLE=yourname.bsky.social
BLUESKY_APP_PASSWORD=...   # a Bluesky app password, not your account password
APP_PASSWORD=...           # gate for the Streamlit UI
```

Then either:

```bash
python src/pipeline.py      # prints JSON for "pet supplies"
streamlit run display.py    # UI at http://localhost:8501
```

## Tests

```bash
pip install -r requirements-dev.txt
pytest
```

The tests replace the Anthropic client with a fake, so they run offline with no API key. They cover the structured-output handling, error paths, the velocity math (including clock skew and fractional-second timestamps) and each Claude step's contract.

## Infrastructure

`terraform/` deploys the app to a single AWS free-tier EC2 instance.

- **bootstrap/**: S3 bucket (versioned, encrypted, public access blocked) and DynamoDB lock table for remote Terraform state
- **networking**: VPC, public subnet, internet gateway, security group
- **secrets**: API keys and passwords stored as SSM Parameter Store SecureStrings, never in code or AMIs
- **compute**: EC2 (Amazon Linux 2023) with an IAM role scoped to its own SSM parameters and log bucket, an Elastic IP, and a user-data script that pulls secrets from SSM at boot and runs the app under systemd
- **storage**: encrypted log bucket with lifecycle rules

```bash
cd terraform/bootstrap && terraform init && terraform apply   # once
cd .. && cp terraform.tfvars.example terraform.tfvars          # fill in values
# set the state bucket name in backend.tf
terraform init && terraform apply
```

A `Dockerfile` is also included for running it in a container.

## Security notes

- The UI has a password gate and a 3-search session limit to cap API spend.

## Known limitations

These are deliberate scope cuts, listed so nobody has to discover them:

- **Ranking is Claude's judgment.** Velocity and trend direction are computed, but the final top 5 and tiers come from the model. There is no evaluation yet measuring whether rankings are consistent across runs or whether extracted products are real.
- **Small sample.** 5 posts per search term, capped at 20 posts per run, to keep cost and latency down.
- **Google Trends** goes through `pytrends`, an unofficial client that can break or get rate limited.
- **HTTP only.** The EC2 deploy serves Streamlit on port 8501 without TLS. Fine for a demo; a real deployment needs a load balancer or reverse proxy with HTTPS.

## Next

The NIST AI RMF audit of this project covered engineering risk (secrets, IAM, infrastructure). The next layer is the model itself: an eval set to measure extraction accuracy, ranking consistency across repeated runs, and hallucinated products.
