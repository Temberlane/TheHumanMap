# The Human Map Ottawa Pilot - Production Scaffold

Users can simply call or text, "I'm at 180 Laurier Avenue East — where's the nearest shower?"
The system geolocates the address, searches verified open-data and provider feeds (211 Ontario, city directories, community shelters), and replies with real-time directions, hours, and accessibility notes.
Built with FastAPI, PostgreSQL + PostGIS, and Twilio, The Human Map works even on flip phones — no app, no data plan, just dignity through information.

## Quick Start

### One-Command Startup

```bash
make dev
```

This will:
1. Start all services (PostgreSQL + PostGIS, Redis, API, Worker, Alembic)
2. Run database migrations
3. Start the FastAPI application on http://localhost:8000

### Prerequisites

- Docker and Docker Compose
- Poetry (for local development)

## Environment Setup

1. Copy the example environment file:
   ```bash
   cp .env.example .env
   ```

2. Edit `.env` and configure the following variables:

   ```env
   # Database
   POSTGRES_USER=humanmap
   POSTGRES_PASSWORD=humanmap
   POSTGRES_DB=humanmap
   DATABASE_URL=postgresql://humanmap:humanmap@localhost:5432/humanmap

   # Redis
   REDIS_URL=redis://localhost:6379/0

   # Twilio (required for SMS/Voice)
   TWILIO_ACCOUNT_SID=your_twilio_account_sid_here
   TWILIO_AUTH_TOKEN=your_twilio_auth_token_here
   TWILIO_PHONE_NUMBER=+1234567890

   # Nominatim (OpenStreetMap geocoding)
   NOMINATIM_USER_AGENT=HumanMapOttawa/1.0

   # API Authentication
   API_KEY=your_api_key_here

   # Environment
   ENVIRONMENT=development
   ```

## Database Setup

### Running Migrations

```bash
make migrate
```

Or manually:
```bash
docker compose run --rm alembic alembic upgrade head
```

### Seeding Data

Seed the database with Ottawa place data:

```bash
make seed
```

Or manually:
```bash
docker compose run --rm api python -m app.db.seed.import_seed
```

This will import 15 curated places including shelters, washrooms, showers, drop-ins, and food services.

## Twilio Webhook Configuration

### SMS Webhook

Configure your Twilio phone number's SMS webhook to:
```
POST https://your-domain.com/webhooks/sms
```

Test with curl:
```bash
curl -X POST http://localhost:8000/webhooks/sms \
  -d "MessageSid=SM123" \
  -d "AccountSid=AC123" \
  -d "From=+1234567890" \
  -d "To=+0987654321" \
  -d "Body=I'm at 180 Laurier Avenue East - where's the nearest washroom?"
```

### Voice Webhook

Configure your Twilio phone number's voice webhook to:
```
POST https://your-domain.com/webhooks/voice
```

The voice system uses TwiML IVR with speech recognition to collect the user's location and needs.

## SMS Command Examples

Users can send SMS messages in natural language:

- "I'm at 180 Laurier Avenue East — where's the nearest washroom?"
- "I need a shelter near 123 Main Street"
- "Where's the nearest shower? I'm at 45.4215, -75.6972"
- "I need a women's shelter tonight at 180 Laurier Ave"
- "Accessible washroom near Rideau Centre"

The system will:
1. Parse the intent (need type, address, filters, time)
2. Geocode the address
3. Find nearby places within 5km (expands to 10km if no results)
4. Rank results by distance and filters
5. Return top 3 results (≤700 characters)

## Provider Update Format

Providers can update capacity information via API:

```bash
curl -X POST http://localhost:8000/providers/update \
  -H "X-API-Key: your_api_key_here" \
  -H "Content-Type: application/json" \
  -d '{
    "place_id": "uuid-here",
    "capacities": [
      {
        "place_id": "uuid-here",
        "metric": "beds",
        "value": 10.0,
        "until": "2024-12-31T23:59:59Z"
      }
    ]
  }'
```

## Ottawa Policy Note

**Important**: For overnight shelter placement, users are directed to call 3-1-1. This is included in all shelter-related SMS responses.

## Development

### Running Tests

```bash
make test
```

Or with coverage:
```bash
pytest --cov=app --cov-report=html
```

### Code Formatting

```bash
make format
```

### Linting

```bash
make lint
```

### Available Make Targets

- `dev` - Start development environment
- `format` - Format code with Black and isort
- `lint` - Run Ruff linter and mypy type checker
- `test` - Run tests with coverage
- `up` - Start all services
- `down` - Stop all services
- `migrate` - Run Alembic migrations
- `seed` - Seed database with Ottawa data
- `clean` - Clean up generated files

## Project Structure

```
.
├── app/
│   ├── models/          # SQLAlchemy database models
│   ├── db/              # Database setup and migrations
│   │   ├── seed/        # Seed data and importers
│   │   └── importers/   # Data import scripts
│   ├── services/        # Core business logic
│   ├── nlu/             # Natural language understanding
│   ├── routers/         # FastAPI route handlers
│   ├── schemas/         # Pydantic request/response models
│   ├── utils/           # Utility functions
│   ├── i18n/            # Internationalization strings
│   └── tasks/            # Celery background tasks
├── tests/               # Test suite
├── docker/              # Dockerfiles
├── alembic/             # Alembic migrations
└── compose.yml          # Docker Compose configuration
```

## API Endpoints

### Public

- `GET /healthz` - Health check endpoint
- `GET /` - Root endpoint with API information

### SMS

- `POST /webhooks/sms` - Twilio SMS webhook handler

### Voice

- `POST /webhooks/voice` - Twilio Voice webhook handler (TwiML IVR)

### Providers

- `POST /providers/update` - Provider capacity updates (API key required)

### Places

- `GET /places/nearby` - Get nearby places (debug endpoint)
- `POST /admin/import/ottawa-washrooms` - Import Ottawa washrooms

## Background Jobs

Celery workers handle nightly data refresh:

- Re-import washrooms from Open Ottawa
- Re-verify stale records (older than 30 days)

Schedule tasks in your Celery beat configuration.

## Testing

The test suite includes:

- **Unit tests**: Ranking, hours logic, geocoding cache, NLU parsing
- **Integration tests**: SMS webhook happy path, provider updates, Twilio webhook format

Coverage target: ≥80% on `services/*.py` and `routers/*.py`

## CI/CD

GitHub Actions workflow runs on PRs:

1. Lint (Ruff)
2. Format check (Black/isort)
3. Type check (mypy strict)
4. Tests with coverage check (fails if <80%)

## Code Quality

- Pre-commit hooks for Ruff, Black, isort, mypy
- All tool configurations in `pyproject.toml`
- Strict type checking enabled

## License

[Add your license here]

## Support

For issues or questions, please [add your support channel here].
