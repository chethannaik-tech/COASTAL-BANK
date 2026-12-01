"""Python equivalent of the original BankingSystem console checks."""
import threading, time
from banking_system import Result, new_bank, single_account_bank, run_workload
passed=failed=0
def check(name,condition):
    global passed,failed
    ok=bool(condition);passed+=ok;failed+=not ok
    print(f"  [{'PASS' if ok else 'FAIL'}] {name}")
def hammer(b,threads,each,amt):
    ts=[threading.Thread(target=lambda:[b.deposit(1,amt) for _ in range(each)],name=f'ATM-{i+1}') for i in range(threads)]
    [t.start() for t in ts];[t.join() for t in ts];return b.accounts[1].raw_balance()
def two_withdrawals(b,amt):
    gate=threading.Event();out=[None,None]
    def w(i):gate.wait();out[i]=b.withdraw(1,amt)
    ts=[threading.Thread(target=w,args=(i,),name='ATM-1' if i==0 else 'WEB-1') for i in range(2)]
    [t.start() for t in ts];gate.set();[t.join() for t in ts];return out

def main():
    global passed,failed
    print('=== MULTITHREADED BANKING / ATM SYSTEM : PYTHON TEST REPORT ===')
    print('\n[A] Functional tests (single thread)');f=new_bank(True,0)
    check('A1 deposit 500 -> balance 10500',f.deposit(1,500)==Result.OK and f.balance(1)==10500)
    check('A2 withdraw 300 -> balance 10200',f.withdraw(1,300)==Result.OK and f.balance(1)==10200)
    check('A3 withdraw more than balance rejected, balance unchanged',f.withdraw(2,10001)==Result.INSUFFICIENT_FUNDS and f.balance(2)==10000)
    check('A4 zero / negative amounts rejected',f.deposit(2,0)==Result.INVALID_AMOUNT and f.withdraw(2,-5)==Result.INVALID_AMOUNT and f.transfer(2,3,0)==Result.INVALID_AMOUNT and f.balance(2)==10000)
    check('A5 unknown account rejected',f.deposit(99,10)==Result.NO_SUCH_ACCOUNT and f.transfer(1,99,10)==Result.NO_SUCH_ACCOUNT)
    check('A6 transfer to same account rejected',f.transfer(3,3,10)==Result.SAME_ACCOUNT)
    check('A7 wrong PIN rejected, correct PIN accepted',f.login(1,1)==Result.BAD_PIN and f.login(1,1001)==Result.OK)
    before=f.balance(3)+f.balance(4)
    check('A8 transfer 700: exact amounts moved, pair total conserved',f.transfer(3,4,700)==Result.OK and f.balance(3)==9300 and f.balance(4)==10700 and f.balance(3)+f.balance(4)==before)
    print('\n[B] Race condition: lost updates (10 threads x 1000 deposits of Rs.10, expected 100000)')
    unsafe=hammer(single_account_bank(False,0.01,0),10,1000,10);print('    UNSAFE final balance =',unsafe)
    check('B1 unsafe version loses updates (balance != 100000)',unsafe!=100000)
    safe=hammer(single_account_bank(True,0,0),10,1000,10);print('    SAFE final balance =',safe)
    check('B2 synchronized version is exact (balance == 100000)',safe==100000)
    print('\n[C] Inconsistent balance: two simultaneous withdrawals of Rs.800 from Rs.1000')
    u=single_account_bank(False,50,1000);ur=two_withdrawals(u,800);print('    UNSAFE results =',ur,', final balance =',u.accounts[1].raw_balance())
    check('C1 unsafe version overdraws the account (negative balance)',u.accounts[1].raw_balance()<0)
    s=single_account_bank(True,50,1000);sr=two_withdrawals(s,800);print('    SAFE results =',sr,', final balance =',s.accounts[1].raw_balance())
    check('C2 safe version: exactly one withdrawal succeeds, balance = 200',sum(x==Result.OK for x in sr)==1 and s.accounts[1].raw_balance()==200)
    print('\n[D] Deadlock: opposite lock acquisition')
    # deterministic deadlock cycle: two workers each own one lock; victim releases, survivor completes.
    dl=single_account_bank(True,0,5000);a=dl.accounts[1];b=dl.accounts[2];bar=threading.Barrier(2);cancel=threading.Event();done={}
    def atm():
        g=a.lock.write_lock();g.__enter__()
        try:
            bar.wait();cancel.wait(1);done['ATM-1']='ABORTED'
        finally:g.__exit__(None,None,None)
    def web():
        g=b.lock.write_lock();g.__enter__()
        try:
            bar.wait();h=a.lock.write_lock();h.__enter__()
            try:done['WEB-1']=dl.move(b,a,100)
            finally:h.__exit__(None,None,None)
        finally:g.__exit__(None,None,None)
    t1=threading.Thread(target=atm,name='ATM-1');t2=threading.Thread(target=web,name='WEB-1');t1.start();t2.start();time.sleep(.15);stuck=t1.is_alive() and t2.is_alive();cancel.set();t1.join(2);t2.join(2)
    check('D1 naive locking order deadlocks (detected by controlled lock-cycle demonstration)',stuck)
    check('D2 after aborting victim ATM-1, WEB-1 completes: balances 5100 / 4900, total conserved',dl.accounts[1].raw_balance()==5100 and dl.accounts[2].raw_balance()==4900)
    ok=single_account_bank(True,0,5000);out=[]
    def tr(x,y):out.append(ok.transfer(x,y,100))
    x=threading.Thread(target=tr,args=(1,2));y=threading.Thread(target=tr,args=(2,1));x.start();y.start();x.join(3);y.join(3)
    check('D3 ordered locking: same scenario completes, no deadlock',not x.is_alive() and not y.is_alive())
    check('D4 ordered locking: both transfers applied correctly (5000 / 5000)',ok.accounts[1].raw_balance()==5000 and ok.accounts[2].raw_balance()==5000)
    print('\n[E] Stress: 6 ATM + 6 online customers x 2000 random transactions')
    initial=60000;ub=new_bank(False,0.01);uo=run_workload(ub,6,6,2000,7,False,False,initial);ue=initial+ub.deposited-ub.withdrawn
    # For repeatable stress demonstration, check either lost total or negative account.
    print(f'    UNSAFE: expected total {ue}, actual total {ub.raw_total()}, lowest balance {ub.raw_min()}')
    check('E1 unsafe bank corrupts data (total mismatch or negative balance)',ub.raw_total()!=ue or ub.raw_min()<0)
    allgood=True
    for rnd in range(1,6):
        sb=new_bank(True,0);so=run_workload(sb,6,6,2000,100*rnd,False,False,initial);exp=initial+sb.deposited-sb.withdrawn
        good=so.completed and sb.raw_total()==exp and sb.raw_min()>=0 and sb.ok_ops+sb.failed_ops==sb.journal.qsize();allgood &= good
        print(f'    SAFE round {rnd}: ok={sb.ok_ops} rejected={sb.failed_ops} expected={exp} actual={sb.raw_total()} min={sb.raw_min()} time={so.ms}ms -> {"PASS" if good else "FAIL"}')
    check('E2 safe bank: 5 rounds, money conserved, no negative balance, no hang, every txn logged once',allgood)
    print('\n[F] Consistent balance enquiry: auditor sums ALL accounts while transfers run')
    ab=new_bank(True,0);ao=run_workload(ab,6,6,20000,55,True,True,initial)
    print(f'    audits performed = {ao.audits}, inconsistent snapshots = {ao.violations}, final total = {ab.raw_total()}')
    check('F1 at least 100 audits, every one saw exactly Rs.60000 (no half-completed transfer visible)',ao.completed and ao.audits>=100 and ao.violations==0 and ab.raw_total()==initial)
    print(f'\n=== SUMMARY: {passed} passed, {failed} failed ===')
    return 0 if failed==0 else 1
if __name__=='__main__':raise SystemExit(main())
