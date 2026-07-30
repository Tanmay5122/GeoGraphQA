import time

from backend.data_collection.rate_limiter import RateLimiter

limiter = RateLimiter(requests_per_second=2)

start = time.time()

for i in range(5):

    limiter.wait()

    print(f"Request {i+1}: {time.time()-start:.2f} sec")