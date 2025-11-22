docker run -d --name redis -p 6379:6379 redis
docker run --name atomi_postgres -e POSTGRES_USER=atomi_user -e POSTGRES_PASSWORD=atomi_password -e POSTGRES_DB=user -p 5432:5432 -v pgdata:/var/lib/postgresql/data -d postgres:15
# Run service
uvicorn app.app:app