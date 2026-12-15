from app.database.redis import redis_client, check_redis_connection

if check_redis_connection():
    print("REDIS CONNECTION SUCCESSFUL!")

    redis_client.set("test_key", "Hello Redis")

    value = redis_client.get("test_key")

    print("Retrieved value:", value)

else:
    print("REDIS CONNECTION FAILED!")