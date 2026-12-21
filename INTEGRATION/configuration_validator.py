"""Validates minimal runtime configuration without exposing secret values."""
class ConfigurationValidator:
    REQUIRED_TYPES={"mode":str}
    def validate(self,config):
        errors=[]
        for key,typ in self.REQUIRED_TYPES.items():
            if key in config and not isinstance(config[key],typ): errors.append(f"{key} must be {typ.__name__}")
        if config.get("mode","OFFLINE").upper() not in {"ONLINE","OFFLINE"}: errors.append("mode must be ONLINE or OFFLINE")
        return {"valid":not errors,"errors":errors}
