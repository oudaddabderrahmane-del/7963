#!/bin/bash
set -e

echo "=============================="
echo "  7963 - Platform Setup"
echo "=============================="

echo ""
echo "[1/4] Installing frontend dependencies..."
cd frontend
npm install
cd ..

echo ""
echo "[2/4] Installing backend dependencies..."
cd backend
pip install -r requirements.txt
cd ..

echo ""
echo "[3/4] Setting up environment files..."
if [ ! -f frontend/.env.local ]; then
  cp frontend/.env.local.example frontend/.env.local
  echo "  → Created frontend/.env.local (edit with your Firebase keys)"
fi

if [ ! -f backend/.env ]; then
  cat > backend/.env << EOF
DATABASE_URL=postgresql+asyncpg://motorsport:motorsport_secret@localhost:5432/motorsport
REDIS_URL=redis://localhost:6379/0
ELASTICSEARCH_URL=http://localhost:9200
SECRET_KEY=change-me-to-something-secure
EOF
  echo "  → Created backend/.env"
fi

echo ""
echo "[4/4] Setup complete!"
echo ""
echo "To run the platform:"
echo "  docker-compose up -d"
echo ""
echo "Or manually:"
echo "  Frontend: cd frontend && npm run dev"
echo "  Backend:  cd backend && uvicorn main:app --reload --port 8000"
echo ""
echo "  Access:"
echo "  - Frontend: http://localhost:3000"
echo "  - API:      http://localhost:8000"
echo "  - Docs:     http://localhost:8000/docs"
echo ""
