import time
import operator

from requestbin.models import Bin

from requestbin import config

class MemoryStorage():
    def __init__(self, bin_ttl):
        self.bin_ttl = bin_ttl
        self.bins = {}
        self.request_count = 0

    def _expire_bins(self):
        expiry = time.time() - self.bin_ttl
        for name, bin in list(self.bins.items()):
            if bin.created < expiry:
                self.bins.pop(name)

    def create_bin(self, private=False, custom_name=None, owner_email=None) -> Bin:
        self._expire_bins()
        bin = Bin(private, custom_name, owner_email)
        if bin.name in self.bins:
            raise ValueError("A bin with this name already exists")
        self.bins[bin.name] = bin
        return self.bins[bin.name]

    def create_request(self, bin, request):
        bin.add(request)
        self.request_count += 1

    def count_bins(self):
        self._expire_bins()
        return len(self.bins)

    def count_requests(self):
        return self.request_count

    def avg_req_size(self):
        return None

    def lookup_bin(self, name) -> Bin:
        self._expire_bins()
        return self.bins[name]

    def get_bins_by_owner(self, owner_email):
        """Retrieve all bins owned by a specific user"""
        self._expire_bins()
        bins = []
        try:
            for bin in self.bins.values():
                if hasattr(bin, 'owner_email') and bin.owner_email == owner_email:
                    bins.append(bin)
            
            # Sort by created time (most recent first)
            bins.sort(key=lambda b: b.created, reverse=True)
            return bins
        except Exception as e:
            print(f"Error getting bins by owner: {e}")
            return []
