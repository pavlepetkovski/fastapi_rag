from pyrate_limiter import Limiter, Rate


user_limit_rate = Rate(10, 60)
limiter = Limiter(user_limit_rate)
