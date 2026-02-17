from pyrate_limiter import Limiter, Rate, Duration


user_limit_rate = Rate(20, Duration.MINUTE)
limiter = Limiter(user_limit_rate)
