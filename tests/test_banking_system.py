import unittest, threading
from banking_system import Result, new_bank, single_account_bank
class BankingSystemTests(unittest.TestCase):
 def setUp(self):self.b=new_bank(True,0)
 def test_opening_balances(self):self.assertEqual(self.b.audit_total(),60000);self.assertEqual(len(self.b.accounts),6)
 def test_login(self):self.assertEqual(self.b.login(1,1001),Result.OK);self.assertEqual(self.b.login(1,1),Result.BAD_PIN)
 def test_missing_account_login(self):self.assertEqual(self.b.login(99,1),Result.NO_SUCH_ACCOUNT)
 def test_deposit(self):self.assertEqual(self.b.deposit(1,500),Result.OK);self.assertEqual(self.b.balance(1),10500)
 def test_withdraw(self):self.assertEqual(self.b.withdraw(1,300),Result.OK);self.assertEqual(self.b.balance(1),9700)
 def test_overdraft(self):self.assertEqual(self.b.withdraw(1,10001),Result.INSUFFICIENT_FUNDS);self.assertEqual(self.b.balance(1),10000)
 def test_invalid_deposit(self):self.assertEqual(self.b.deposit(1,0),Result.INVALID_AMOUNT)
 def test_invalid_withdraw(self):self.assertEqual(self.b.withdraw(1,-1),Result.INVALID_AMOUNT)
 def test_invalid_transfer(self):self.assertEqual(self.b.transfer(1,2,0),Result.INVALID_AMOUNT)
 def test_unknown_account_deposit(self):self.assertEqual(self.b.deposit(99,5),Result.NO_SUCH_ACCOUNT)
 def test_unknown_account_transfer(self):self.assertEqual(self.b.transfer(1,99,5),Result.NO_SUCH_ACCOUNT)
 def test_same_account(self):self.assertEqual(self.b.transfer(1,1,5),Result.SAME_ACCOUNT)
 def test_transfer_pair_total(self):self.b.transfer(1,2,700);self.assertEqual((self.b.balance(1),self.b.balance(2)),(9300,10700));self.assertEqual(self.b.audit_total(),60000)
 def test_safe_parallel_deposits(self):
  x=single_account_bank(True,0,0);ts=[threading.Thread(target=lambda:[x.deposit(1,10) for _ in range(100)]) for _ in range(10)]
  [t.start() for t in ts];[t.join() for t in ts];self.assertEqual(x.accounts[1].balance,10000)
 def test_safe_parallel_withdrawals(self):
  x=single_account_bank(True,10,1000);out=[];gate=threading.Event()
  def w():gate.wait();out.append(x.withdraw(1,800))
  ts=[threading.Thread(target=w) for _ in range(2)];[t.start() for t in ts];gate.set();[t.join() for t in ts]
  self.assertEqual(out.count(Result.OK),1);self.assertEqual(x.accounts[1].balance,200)
 def test_snapshot(self):self.assertEqual(len(self.b.snapshot()),6)
 def test_audit(self):self.assertEqual(self.b.audit_total(),sum(a.balance for a in self.b.accounts.values()))
 def test_transfer_only_transaction(self):
  before=self.b.audit_total();self.b.transfer(1,2,50);self.assertEqual(self.b.audit_total(),before)
 def test_negative_balance_prevented_safe(self):self.b.withdraw(1,999999);self.assertGreaterEqual(self.b.raw_min(),0)
if __name__=='__main__':unittest.main()
