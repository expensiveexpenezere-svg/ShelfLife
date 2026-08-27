from django.contrib import messages
from django.shortcuts import redirect
from django.utils.http import url_has_allowed_host_and_scheme


def csrf_failure(request, reason=""):
    """Recover gracefully when a stale browser tab submits an old token."""
    messages.error(request, "Your form session expired. The page was refreshed; please submit the form again.")
    referer = request.META.get("HTTP_REFERER", "")
    if url_has_allowed_host_and_scheme(
        referer, allowed_hosts={request.get_host()}, require_https=request.is_secure()
    ):
        return redirect(referer)
    return redirect("home")
