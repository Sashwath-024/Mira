from .acquire import get,direct,ROOT,ThreadPoolExecutor
SOURCES="""babi 553624 ea49db2cdb2eb5a0d530e637e937efc2dfcd7622a1b99e542b1d7991ec9c5ac9
data_imputation 283521 ed6ad47a8dac05c6ef5423f7ce4b278ec7b1a0d244bd3490d83e151a89929110
dyck 3049846 e77c7995f7712f6c8b8801c84f5e201782d7acd3f4570aae98db0f7a72f1792b
entity_matching 537190 187fbf9b352d7e51e4eb99fee2856b1f565ad708875e4b22faa7418ea690ca0f
hellaswag 1237753 09fdf7f73d8c4589fbfbb8b7425cc2272f12889a274d4849d42330c0dbdf2f60
imdb 179758 eb56e5da13339a550658d6fcc5fd9c4653544769271534fc09989fc7c5dc6b2a
lsat 2642128 0a2854814410a7aac291e32f50b3b8f7050b219a1207b1df6683bf9c853943d5
truthful_qa 1517642 7265953c92540399bcbbb421df49cde7a847a001d4735b16c6e64fdc748c9c63""".splitlines()


if __name__=="__main__":
    import sys
    from . import acquire
    sys.path.insert(0,str(direct(ROOT/"data/pilot11-reader")))
    import pyarrow as pa
    import pyarrow.parquet as pq
    acquire.pa,acquire.pq=pa,pq
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(get,SOURCES))
