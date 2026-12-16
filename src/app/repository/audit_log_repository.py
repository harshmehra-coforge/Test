"""
AuditLogRepository: CRUD for audit_log records.
"""
class AuditLogRepository:
    def log(self, entity_type, entity_id, operation):
        # TODO: insert audit log
        raise NotImplementedError
    def get_all(self):
        # TODO: select all audit logs
        raise NotImplementedError
