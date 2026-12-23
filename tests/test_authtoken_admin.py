from types import SimpleNamespace

from django.contrib.admin import site
from django.test import RequestFactory, SimpleTestCase

from rest_framework.authtoken.models import Token


class TestAdminDeleteUserWithToken(SimpleTestCase):
    """
    Deleting a user who has a token also requires `authtoken.delete_token`
    (#10148).

    The admin checks delete permissions on the model the collector deletes,
    which is the concrete `Token`, not the `TokenProxy` the admin shows. With
    no admin registered for `Token` the check was skipped entirely.
    """

    def request_with(self, perm):
        user = SimpleNamespace(has_perm=lambda perm_to_check: perm_to_check == perm)
        return SimpleNamespace(user=user)

    def test_the_token_model_requires_its_delete_permission(self):
        token_admin = site._registry.get(Token)

        assert token_admin is not None, 'deleting a user with a token must check authtoken.delete_token'
        assert not token_admin.has_delete_permission(self.request_with('auth.delete_user'))
        assert token_admin.has_delete_permission(self.request_with('authtoken.delete_token'))

    def test_the_token_admin_is_not_reachable_from_the_admin_index(self):
        token_admin = site._registry[Token]
        request = RequestFactory().get('/admin/')

        assert not token_admin.has_module_permission(request)
        assert not token_admin.has_view_permission(request)
        assert not token_admin.has_add_permission(request)
        assert not token_admin.has_change_permission(request)
