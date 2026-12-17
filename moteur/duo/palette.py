# Palettes officielles choisies par Maréva (16 déc. 2026)
def h(s): s=s.lstrip('#'); return tuple(int(s[i:i+2],16)/255 for i in (0,2,4))
# Série NOËL (palette 1 « happy »)
NOEL={'nuit':h('32254C'),'lavande':h('9B82BC'),'mauve':h('9E6A85'),'brume':h('AAA3C6'),'violet':h('685592'),
      'rouge':h('CB4A5F'),'prune':h('6D3D5A'),'or':h('E98F43'),'rose':h('E0A7AF'),'gris':h('71696F')}
# Série HORREUR (palette 2)
HORREUR={'braise':h('D47545'),'prune':h('492B42'),'brique':h('964B44'),'flamme':h('F9CD89'),'nuit':h('1B183C'),
         'violet':h('6F5D7F'),'cendre':h('A9A0B4'),'lilas':h('9083A8'),'rose':h('D59CB6'),'taupe':h('786665')}
