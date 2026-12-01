"""Capture real screenshots of the Python Tkinter GUI. Requires Pillow and a desktop display."""
import tkinter as tk, time
from pathlib import Path
from PIL import ImageGrab
from app import BankingGUI
OUT=Path(__file__).parent/'screenshots';OUT.mkdir(exist_ok=True)
root=tk.Tk();g=BankingGUI(root);root.geometry('1120x850+0+0')
def shot(name):
 root.update_idletasks();ImageGrab.grab().save(OUT/(name+'.png'));print('Captured',name)
def after_manual(next_fn):
 if g.in_flight:root.after(40,lambda:after_manual(next_fn))
 else:root.after(150,next_fn)
def start():
 shot('01_startup')
 g.pin.set('1001')
 for kind,amt in [('DEPOSIT','500'),('WITHDRAW','300'),('TRANSFER','700')]:
  g.amount.set(amt);g.manual_action(kind)
  # Wait for each worker sequentially without blocking the Tk main loop.
  def wait_one(idx=0):
   if g.in_flight:root.after(40,lambda:wait_one(idx));return
   if idx<2:
    k,a=[('DEPOSIT','500'),('WITHDRAW','300'),('TRANSFER','700')][idx+1];g.amount.set(a);g.manual_action(k);root.after(40,lambda:wait_one(idx+1))
   else:root.after(150,manual_done)
  root.after(40,lambda:wait_one(0));return

def manual_done():
 shot('02_manual_operations');g.reset_bank('Screenshot setup');g.atm_n.set(6);g.web_n.set(6);g.ops.set(1800);g.think.set(2);g.start_sim()
 root.after(250,lambda:shot('03_simulation_running'));root.after(300,poll_safe)
def poll_safe():
 if g.sim_running:root.after(100,poll_safe);return
 root.after(150,lambda:(shot('04_simulation_safe_result'),start_unsafe()))
def start_unsafe():
 g.change_mode(False);g.ops.set(1800);g.think.set(1);g.start_sim();root.after(300,poll_unsafe)
def poll_unsafe():
 if g.sim_running:root.after(100,poll_unsafe);return
 root.after(150,lambda:(shot('05_simulation_unsafe_result'),start_deadlock()))
def start_deadlock():
 g.tabs.select(2);g.run_deadlock(True);root.after(100,poll_deadlock)
def poll_deadlock():
 if g.demo_running:root.after(100,poll_deadlock);return
 root.after(200,lambda:(shot('06_deadlock_demo'),root.destroy()))
root.after(500,start);root.mainloop()
print('Screenshots saved in',OUT)
