import unittest
from decoder import execution_price
class DecoderTests(unittest.TestCase):
    def test_prices(self):
        def row(i,m,a): return {"accountIndex":i,"mint":m,"uiTokenAmount":{"amount":str(a),"decimals":2}}
        tx={"transaction":{"message":{"accountKeys":["base","quote"]}},"meta":{"err":None,"preTokenBalances":[row(0,"B",10000),row(1,"Q",10000)],"postTokenBalances":[row(0,"B",9000),row(1,"Q",10200)]}}
        from decimal import Decimal
        self.assertEqual(execution_price(tx,"base","quote","B","Q"),Decimal("0.2"))
        self.assertIsNone(execution_price(tx,"missing","quote","B","Q"))
        tx["meta"]["postTokenBalances"][1]=row(1,"Q",9800)
        self.assertIsNone(execution_price(tx,"base","quote","B","Q"))
        tx["meta"]["err"]={"failed":True}
        self.assertIsNone(execution_price(tx,"base","quote","B","Q"))
if __name__=="__main__": unittest.main()
