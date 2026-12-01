"""Tkinter GUI integration smoke test. Run: xvfb-run -a python gui_smoke_test.py (or on a desktop)."""
import tkinter as tk
from app import BankingGUI

def main():
    root=tk.Tk();g=BankingGUI(root);passed=failed=0;stage={'n':0}
    def check(label,ok):
        nonlocal passed,failed
        print(f"  [{'PASS' if ok else 'FAIL'}] {label}")
        if ok:passed+=1
        else:failed+=1
    def finish():
        root.destroy();print(f'\n=== GUI SMOKE TEST SUMMARY: {passed} passed, {failed} failed ===')
    def step0():
        check('GUI creates three tabs',g.tabs.index('end')==3)
        check('Startup has six accounts and Rs.60,000',len(g.bank.accounts)==6 and g.bank.audit_total()==60000)
        check('Startup verdict is CONSISTENT',g.verdict_label.cget('text')=='CONSISTENT')
        g.pin.set('1001');g.amount.set('500');g.manual_action('DEPOSIT');root.after(100,wait_deposit)
    def wait_deposit():
        if g.in_flight:root.after(50,wait_deposit);return
        g.refresh();check('Manual deposit updates account 1 to Rs.10,500',g.bank.accounts[1].balance==10500)
        g.amount.set('300');g.manual_action('WITHDRAW');root.after(100,wait_withdraw)
    def wait_withdraw():
        if g.in_flight:root.after(50,wait_withdraw);return
        g.refresh();check('ATM withdrawal updates balance and cash dispenser',g.bank.accounts[1].balance==10200 and g.dispenser.sum()==300)
        g.amount.set('700');g.manual_action('TRANSFER');root.after(100,wait_transfer)
    def wait_transfer():
        if g.in_flight:root.after(50,wait_transfer);return
        g.refresh();check('Transfer updates source and destination balances',g.bank.accounts[1].balance==9500 and g.bank.accounts[2].balance==10700)
        check('Bank remains consistent after manual transactions',g.verdict_label.cget('text')=='CONSISTENT')
        g.reset_bank('Test reset');g.refresh();check('Reset restores six accounts to Rs.10,000',g.bank.audit_total()==60000)
        g.atm_n.set(2);g.web_n.set(2);g.ops.set(100);g.think.set(0);g.start_sim();root.after(50,wait_sim)
    def wait_sim():
        if g.sim_running:root.after(50,wait_sim);return
        g.refresh();check('SAFE simulation finishes and progress reaches 100%',g.progress['value']==100)
        check('SAFE simulation preserves bank consistency',g.verdict_label.cget('text')=='CONSISTENT')
        g.change_mode(False);g.refresh();check('UNSAFE mode selection resets bank',not g.bank.safe and g.bank.audit_total()==60000)
        g.change_mode(True);g.refresh();check('Switching back to SAFE mode works',g.bank.safe)
        g.run_deadlock(False);root.after(50,wait_fixed)
    def wait_fixed():
        if g.demo_running:root.after(50,wait_fixed);return
        check('Fixed ordered-locking deadlock demo completes',g.dead_status.cget('text').startswith('No deadlock'))
        g.run_deadlock(True);root.after(50,wait_naive)
    def wait_naive():
        if g.demo_running:root.after(50,wait_naive);return
        msg=g.dead_status.cget('text')
        check('Naive locking demo detects deadlock and recovers',msg.startswith('DEADLOCK detected') and 'acc1=5,100' in msg and 'acc2=4,900' in msg)
        finish()
    root.after(100,step0);root.mainloop()
    return 0 if failed==0 else 1
if __name__=='__main__':raise SystemExit(main())
