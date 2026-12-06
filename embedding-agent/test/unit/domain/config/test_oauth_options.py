"""Unit tests for the OAuth options."""

import pytest
from pytest_mock import MockerFixture

from cocktails_embedding_agent.domain.config import oauth_options as module

_CLIENT_ENV = {
    "OAUTH_DOMAIN": "auth.example.com",
    "OAUTH_CLIENT_ID": "client",
    "OAUTH_CLIENT_SECRET": "secret",
    "OAUTH_AUDIENCE": "api-id",
}


class TestOAuthOptions:
    def test_provider_defaults_to_auth0_and_requires_a_scope(self, mocker: MockerFixture) -> None:
        mocker.patch.dict("os.environ", _CLIENT_ENV, clear=True)
        mocker.patch.object(module, "_oauth_options", None)

        with pytest.raises(ValueError, match="OAUTH_WRITE_EMBEDDINGS_SCOPE"):
            module.get_oauth_options()

    def test_auth0_loads_with_a_scope(self, mocker: MockerFixture) -> None:
        mocker.patch.dict("os.environ", {**_CLIENT_ENV, "OAUTH_WRITE_EMBEDDINGS_SCOPE": "write:embeddings"}, clear=True)
        mocker.patch.object(module, "_oauth_options", None)

        options = module.get_oauth_options()

        assert options.provider == "auth0"
        assert options.scope == "write:embeddings"

    def test_zitadel_needs_no_scope(self, mocker: MockerFixture) -> None:
        mocker.patch.dict("os.environ", {**_CLIENT_ENV, "OAUTH_PROVIDER": "zitadel"}, clear=True)
        mocker.patch.object(module, "_oauth_options", None)

        options = module.get_oauth_options()

        assert options.provider == "zitadel"
        assert options.scope == ""
