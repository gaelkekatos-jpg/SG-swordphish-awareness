import pytest

from Main.models import AnonymousTarget, Target, TargetList

pytestmark = pytest.mark.django_db


def add_anonymous_targets(campaign, count, **flags):
    targets = []
    for _ in range(count):
        target = AnonymousTarget.objects.create(**flags)
        campaign.anonymous_targets.add(target)
        targets.append(target)
    return targets


class TestCampaignStatistics:

    def test_links_clicked_empty(self, campaign):
        assert campaign.links_clicked() == 0

    def test_links_clicked_mixed(self, campaign):
        add_anonymous_targets(campaign, 3, link_clicked=True)
        add_anonymous_targets(campaign, 2, link_clicked=False)
        assert campaign.links_clicked() == 3

    def test_mails_open_empty(self, campaign):
        assert campaign.mails_open() == 0

    def test_mails_open_mixed(self, campaign):
        add_anonymous_targets(campaign, 2, mail_opened=True)
        add_anonymous_targets(campaign, 4, mail_opened=False)
        assert campaign.mails_open() == 2

    def test_mails_reported_empty(self, campaign):
        assert campaign.mails_reported() == 0

    def test_mails_reported_mixed(self, campaign):
        add_anonymous_targets(campaign, 1, reported=True)
        add_anonymous_targets(campaign, 3, reported=False)
        assert campaign.mails_reported() == 1

    def test_forms_submitted_empty(self, campaign):
        assert campaign.forms_submitted() == 0

    def test_forms_submitted_mixed(self, campaign):
        add_anonymous_targets(campaign, 4, form_submitted=True)
        add_anonymous_targets(campaign, 1, form_submitted=False)
        assert campaign.forms_submitted() == 4

    def test_attachments_open_empty(self, campaign):
        assert campaign.attachments_open() == 0

    def test_attachments_open_mixed(self, campaign):
        add_anonymous_targets(campaign, 2, attachment_opened=True)
        add_anonymous_targets(campaign, 5, attachment_opened=False)
        assert campaign.attachments_open() == 2

    def test_count_targets_empty(self, campaign):
        assert campaign.count_targets() == 0

    def test_count_targets_sums_target_lists(self, campaign, swordphish_user):
        list1 = TargetList.objects.create(name="List 1", author=swordphish_user)
        for i in range(3):
            list1.targets.add(Target.objects.create(mail_address=f"user{i}@list1.example.com"))

        list2 = TargetList.objects.create(name="List 2", author=swordphish_user)
        for i in range(2):
            list2.targets.add(Target.objects.create(mail_address=f"user{i}@list2.example.com"))

        campaign.targets.add(list1, list2)
        assert campaign.count_targets() == 5


class TestTemplateIsUsed:

    def test_unused_template(self, template_factory):
        template = template_factory(name="Unused")
        assert template.is_used() == 0

    def test_used_as_mail_template(self, campaign, mail_template):
        assert mail_template.is_used() == 1

    def test_used_as_attachment_template(self, campaign_factory, template_factory):
        template = template_factory(name="Attachment", template_type="3")
        campaign_factory(name="Attach campaign", attachment_template=template)
        assert template.is_used() == 1

    def test_used_as_onclick_action(self, campaign_factory, template_factory):
        template = template_factory(name="Onclick", template_type="4")
        campaign_factory(name="Onclick campaign", onclick_action=template)
        assert template.is_used() == 1

    def test_used_as_fake_form(self, campaign_factory, template_factory):
        template = template_factory(name="Fake form", template_type="6")
        campaign_factory(name="Fake form campaign", fake_form=template)
        assert template.is_used() == 1

    def test_used_as_fake_ransom(self, campaign_factory, template_factory):
        template = template_factory(name="Fake ransom", template_type="7")
        campaign_factory(name="Fake ransom campaign", fake_ransom=template)
        assert template.is_used() == 1

    def test_counts_multiple_campaigns(self, campaign_factory, template_factory):
        template = template_factory(name="Shared attachment", template_type="3")
        campaign_factory(name="Campaign A", attachment_template=template)
        campaign_factory(name="Campaign B", attachment_template=template)
        assert template.is_used() == 2


class TestTargetListIsUsed:

    def test_unused_target_list(self, swordphish_user):
        target_list = TargetList.objects.create(name="Unused list", author=swordphish_user)
        assert target_list.is_used() == 0

    def test_used_target_list(self, campaign, swordphish_user):
        target_list = TargetList.objects.create(name="Used list", author=swordphish_user)
        campaign.targets.add(target_list)
        assert target_list.is_used() == 1
