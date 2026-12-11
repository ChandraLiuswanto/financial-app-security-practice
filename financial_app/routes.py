"""Maps each URL to a service. Every handler returns (status, body)."""
from . import auth
from .services import practice_price, reports, settings, watchlist


def need_user(handler):
    """Only signed-in users may call this route."""
    def wrapped(req):
        user = auth.current_user(req["token"])
        if user is None:
            return 401, {"message": "Please sign in."}
        return handler(req, user)
    return wrapped


def sign_in(req):
    token = auth.sign_in(req["body"].get("username"), req["body"].get("password"))
    if token is None:
        return 401, {"message": "Wrong username or password."}
    return 200, {"token": token}


@need_user
def me(req, user):
    return 200, user


@need_user
def sign_out(req, user):
    auth.sign_out(req["token"])
    return 200, {"message": "Signed out."}


def prices(req):
    return practice_price.list_prices()


def price(req):
    return practice_price.get_price(req["query"].get("symbol"))


def history(req):
    return practice_price.price_history(req["query"].get("symbol"))


@need_user
def report(req, user):
    q = req["query"]
    return reports.price_report(q.get("symbol"), q.get("start"), q.get("end"))


@need_user
def watchlist_get(req, user):
    return watchlist.get_watchlist(user)


@need_user
def watchlist_add(req, user):
    return watchlist.add_symbol(user, req["body"].get("symbol"))


@need_user
def watchlist_remove(req, user):
    return watchlist.remove_item(user, req["body"].get("id"))


@need_user
def settings_get(req, user):
    return settings.get_settings()


@need_user
def settings_change(req, user):
    return settings.change_setting(user, req["body"].get("name"), req["body"].get("value"))


ROUTES = {
    ("POST", "/api/sign-in"): sign_in,
    ("POST", "/api/sign-out"): sign_out,
    ("GET", "/api/me"): me,
    ("GET", "/api/prices"): prices,
    ("GET", "/api/price"): price,
    ("GET", "/api/history"): history,
    ("GET", "/api/report"): report,
    ("GET", "/api/watchlist"): watchlist_get,
    ("POST", "/api/watchlist"): watchlist_add,
    ("POST", "/api/watchlist/remove"): watchlist_remove,
    ("GET", "/api/settings"): settings_get,
    ("POST", "/api/settings"): settings_change,
}
