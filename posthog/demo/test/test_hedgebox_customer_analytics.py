from posthog.test.base import BaseTest

from posthog.demo.products.hedgebox.matrix import HedgeboxMatrix
from posthog.models import Group

from products.customer_analytics.backend.models.account import Account
from products.customer_analytics.backend.models.team_customer_analytics_config import TeamCustomerAnalyticsConfig


class TestHedgeboxCustomerAnalyticsAccounts(BaseTest):
    def _make_group(self, group_key: str, properties: dict) -> None:
        Group.objects.create(
            team_id=self.team.pk,
            group_key=group_key,
            group_type_index=0,
            group_properties=properties,
            version=0,
        )

    def _run(self) -> None:
        matrix = HedgeboxMatrix(seed="ca-test", n_clusters=0)
        matrix.is_complete = True
        matrix._set_up_customer_analytics_accounts(self.team, self.user)

    def test_creates_accounts_from_company_groups_and_configures_index(self):
        self._make_group("acme-id", {"name": "Acme", "industry": "technology", "team_size": 3})
        self._make_group("globex-id", {"name": "Globex", "industry": "finance", "team_size": 1})
        self._make_group("social-id", {"name": "Jane Doe", "team_size": 1})  # personal circle, no industry

        self._run()

        config = TeamCustomerAnalyticsConfig.objects.get(team=self.team)
        assert config.account_group_type_index == 0

        accounts = {a.external_id: a for a in Account.objects.for_team(self.team.pk)}
        assert set(accounts) == {"acme-id", "globex-id"}
        assert accounts["acme-id"].name == "Acme"
        assert accounts["acme-id"].properties.account_owner is not None
        assert accounts["acme-id"].properties.account_owner.email == self.user.email
        assert accounts["acme-id"].properties.stripe_customer_id == "cus_acme-id"

    def test_is_idempotent(self):
        self._make_group("acme-id", {"name": "Acme", "industry": "technology", "team_size": 3})

        self._run()
        self._run()

        assert Account.objects.for_team(self.team.pk).count() == 1

    def test_no_company_groups_still_sets_config(self):
        self._make_group("social-id", {"name": "Jane Doe", "team_size": 1})

        self._run()

        config = TeamCustomerAnalyticsConfig.objects.get(team=self.team)
        assert config.account_group_type_index == 0
        assert Account.objects.for_team(self.team.pk).count() == 0
