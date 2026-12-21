"""Provider-neutral search adapter; no fabricated results."""
class WebSearch:
    def __init__(self,provider=None): self.provider=provider
    def search(self,query,limit=5):
        if not isinstance(query,str) or not query.strip() or len(query)>500: return {"ok":False,"error":"invalid_query","results":[]}
        if isinstance(limit,bool) or not isinstance(limit,int) or not 1<=limit<=10:return {"ok":False,"error":"invalid_limit","results":[]}
        if not callable(self.provider):return {"ok":False,"error":"provider_not_configured","results":[]}
        try:
            results=self.provider(query.strip(),limit)
            if not isinstance(results,list):raise TypeError
            return {"ok":True,"results":results[:limit]}
        except Exception:return {"ok":False,"error":"provider_failed","results":[]}
