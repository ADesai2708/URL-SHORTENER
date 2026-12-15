import redis

# Create Redis connection
redis_client = redis.Redis(
    host="localhost",
    port=6379,
    db=0,
    decode_responses=True
)


# Function to verify Redis connection
def check_redis_connection():
    try:
        redis_client.ping()
        return True
    except redis.RedisError:
        return False