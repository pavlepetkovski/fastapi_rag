from pyrate_limiter import Limiter, Rate, Duration

from application.core.config import get_rate_limiter_rpm

rpm = get_rate_limiter_rpm()
user_limit_rate = Rate(rpm, Duration.MINUTE)
limiter = Limiter(user_limit_rate)
