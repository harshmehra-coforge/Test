"""
PolicyService: issue/renew policies, validate attributes.
"""
class PolicyService:
    def issue_policy(self, quote_id, data):
        # TODO: validate quote, create policy per business rules
        raise NotImplementedError
    def renew_policy(self, policy_id, data):
        # TODO: renew effective/expiration dates
        raise NotImplementedError
