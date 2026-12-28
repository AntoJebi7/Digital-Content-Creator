// A sign up form: wrong address, corrected, a plan picked from a list, keyboard, loading, done.
UI.run({ ground: 'rgb(244, 246, 250)', state: { plan: 'Starter', email: '', open: false, news: false, send: '', toast: false }, view: (s, L) => {
  const c = UI.parts(L, { page: [244, 246, 250] }), wide = L.kind === 'wide';
  const form = c.col(c.text('Create your space', wide ? 50 : 56) + c.field({ key: 'mail', label: 'Work email', hint: 'name@company.com', state: s.email, msg: s.email === 'error' ? 'This address has no ending' : s.email === 'ok' ? 'Looks good' : 'We only use it to sign you in' }, s)
    + c.select({ key: 'plan', label: 'Plan', value: s.plan, items: ['Starter', 'Team', 'Studio'], open: s.open }, s) + c.row(c.toggle({ key: 'news', on: s.news }, s) + c.text('Send me product news', 29)) + c.button({ key: 'go', label: 'Create space', done: 'Space created', state: s.send, w: '100%' }, s), { gap: c.px(wide ? 24 : 34) });
  return c.page(c.el({ position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center' }, c.card(form, { width: c.px(wide ? 800 : 860), padding: c.px(wide ? 44 : 54), boxShadow: `0px ${c.px(20)} ${c.px(60)} 0px rgba(20, 30, 60, 0.08)` })) + c.toast({ key: 'toast', open: s.toast, text: 'Welcome, Mia. Your space is ready', bottom: L.kind === 'tall' ? 430 : 40 }));
} }, (f) => {
  f.wait(.5).type('mail', 'mia@orbit').wait(.25).press('Tab', (s) => { s.email = 'error'; }, { focus: 'plan' }).wait(.9);
  f.click('mail', (s) => { s.email = ''; }, { focus: 'mail' }).wait(.15).type('mail', '.studio').press('Tab', (s) => { s.email = 'ok'; }, { focus: 'plan' }).wait(.45);
  f.click('plan', (s) => { s.open = true; }).wait(.25).click('plan-menu-Team', (s) => { s.plan = 'Team'; s.open = false; }).wait(.3).click('news', (s) => { s.news = true; }, { dur: .24 }).wait(.35);
  f.click('go', (s) => { s.send = 'busy'; }, { dur: .4 }).wait(1.1).play('success', { g: .25 }).set((s) => { s.send = 'done'; }, { dur: .42 }).wait(.3).set((s) => { s.toast = true; }, { dur: .4 }).end(1.6);
});
