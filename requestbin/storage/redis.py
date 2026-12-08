from __future__ import absolute_import

import time
import pickle
import traceback
import redis
import ssl

from requestbin.models import Bin

from requestbin import config

class RedisStorage():
    prefix = config.REDIS_PREFIX

    def __init__(self, bin_ttl):
        self.bin_ttl = bin_ttl
        
        # Configure Redis connection with SSL support for SAP BTP
        redis_kwargs = {
            'host': config.REDIS_HOST,
            'port': config.REDIS_PORT,
            'db': config.REDIS_DB,
            'password': config.REDIS_PASSWORD,
            'decode_responses': False,  # Keep binary for pickle compatibility
            'socket_connect_timeout': 30,
            'socket_timeout': 30
        }
        
        # Add SSL configuration if enabled
        if getattr(config, 'REDIS_SSL', False):
            redis_kwargs['ssl'] = True
            redis_kwargs['ssl_cert_reqs'] = getattr(config, 'REDIS_SSL_CERT_REQS', ssl.CERT_REQUIRED)
            redis_kwargs['ssl_check_hostname'] = False  # SAP BTP Redis may not have matching hostname
        
        # Initialize Redis client
        self.redis = redis.StrictRedis(**redis_kwargs)

    def _key(self, name):
        return '{}_{}'.format(self.prefix, name)

    def _request_count_key(self):
        return '{}-requests'.format(self.prefix)

    def create_bin(self, private=False, custom_name=None, owner_email=None) -> Bin:
        bin = Bin(private, custom_name, owner_email)
        key = self._key(bin.name)
        if not self.redis.set(key, bin.dump(), nx=True):
            raise ValueError("A bin with this name already exists")
        self.redis.expireat(key, int(bin.created+self.bin_ttl))
        return bin

    def create_request(self, bin: Bin, request):
        bin.add(request)
        key = self._key(bin.name)
        self.redis.set(key, bin.dump())
        self.redis.expireat(key, int(bin.created+self.bin_ttl))

        self.redis.setnx(self._request_count_key(), 0)
        self.redis.incr(self._request_count_key())

    def count_bins(self):
        keys = self.redis.keys("{}_*".format(self.prefix))
        return len(keys)

    def count_requests(self):
        return int(self.redis.get(self._request_count_key()) or 0)

    def avg_req_size(self):
        keys = self.redis.dbsize()
        if not keys:
            return 0
        return self.redis.info('memory')['used_memory'] / keys / 1024

    def lookup_bin(self, name):
        key = self._key(name)
        serialized_bin = self.redis.get(key)
        try:
            bin = Bin.load(serialized_bin)
            return bin
        except TypeError as e:
            self.redis.delete(key) # clear bad data
            raise KeyError("Bin not found")
        except Exception as e:
            traceback.print_exc()
            raise KeyError("Bin not found")

    def get_bins_by_owner(self, owner_email):
        """Retrieve all bins owned by a specific user"""
        bins = []
        try:
            # Get all bin keys
            keys = self.redis.keys("{}_*".format(self.prefix))
            
            for key in keys:
                try:
                    serialized_bin = self.redis.get(key)
                    if serialized_bin:
                        bin = Bin.load(serialized_bin)
                        # Filter by owner_email
                        if hasattr(bin, 'owner_email') and bin.owner_email == owner_email:
                            bins.append(bin)
                except Exception as e:
                    # Skip bins that can't be loaded
                    continue
            
            # Sort by created time (most recent first)
            bins.sort(key=lambda b: b.created, reverse=True)
            return bins
        except Exception as e:
            print(f"Error getting bins by owner: {e}")
            traceback.print_exc()
            return []
