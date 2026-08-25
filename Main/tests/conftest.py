from datetime import timedelta

import pytest
from django.contrib.auth.models import User
from django.utils import timezone

from LocalUsers.models import SwordphishUser
from Main.models import Campaign, PhishmailDomain, Template


@pytest.fixture
def swordphish_user(db):
    user = User.objects.create_user(username="tester", email="tester@example.com", password="password")
    return SwordphishUser.objects.get(user=user)


@pytest.fixture
def phishmail_domain(db):
    return PhishmailDomain.objects.create(domain="example.com")


@pytest.fixture
def template_factory(swordphish_user):
    def make_template(name="Mail template", template_type="1"):
        return Template.objects.create(
            author=swordphish_user,
            name=name,
            title="Title",
            text="<p>Body</p>",
            template_type=template_type,
        )

    return make_template


@pytest.fixture
def mail_template(template_factory):
    return template_factory()


@pytest.fixture
def campaign_factory(swordphish_user, phishmail_domain, mail_template):
    def make_campaign(name="Campaign", **kwargs):
        start = timezone.now()
        defaults = {
            "author": swordphish_user,
            "mail_template": mail_template,
            "from_domain": phishmail_domain,
            "from_name": "sender",
            "start_date": start,
            "end_date": start + timedelta(days=7),
        }
        defaults.update(kwargs)
        return Campaign.objects.create(name=name, **defaults)

    return make_campaign


@pytest.fixture
def campaign(campaign_factory):
    return campaign_factory()
