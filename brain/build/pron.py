"""Correct pronunciation of anatomical words, applied on the phonemes."""
import re
P={'anatomists':'ənˈæɾəmɪsts','Descartes':'deɪkˈɑːɹt','habenula':'həbˈɛnjʊlə','putamen':'pjuːtˈeɪmən','cingulate':'sˈɪŋɡjʊlət','entorhinal':'ˌɛntəɹˈaɪnəl','Wernicke':'vˈɛɹnɪkə',"Wernicke's":'vˈɛɹnɪkəz','raphe':'ɹˈeɪfi','coeruleus':'səɹˈuːliəs','nuclei':'nˈuːkliˌaɪ','medulla':'mədˈʌlə','striatum':'stɹaɪˈeɪɾəm','noradrenaline':'nˌɔːɹədɹˈɛnəlɪn','orbitofrontal':'ˌɔːɹbɪɾoʊfɹˈʌntəl','temporoparietal':'tˌɛmpəɹoʊpəɹˈaɪəɾəl','somatosensory':'səmˌæɾəsˈɛnsəɹi','callosum':'kəlˈoʊsəm','stagecoaches':'stˈeɪdʒkˌoʊtʃᵻz','ento':'ˈɛntoʊ','periaqueductal':'pˌɛɹiˌækwɪdˈʌktəl','mesolimbic':'mˌiːzoʊlˈɪmbɪk','mesocortical':'mˌiːzoʊkˈɔːɹɾɪkəl','dorsolateral':'dˌɔːɹsoʊlˈæɾɚɹəl','ventromedial':'vˌɛntɹoʊmˈiːdiəl','thalamus':'θˈæləməs','hypothalamus':'hˌaɪpoʊθˈæləməs','A C C':'ˌeɪsˌiːsˈiː','V T A':'vˌiːtˌiːˈeɪ'}
_c={}
def phon(tok,s):
    o=tok.phonemize(s,'en-us')
    for w,t in sorted(P.items(),key=lambda x:-len(x[0])):
        if not t or not re.search(rf'\b{re.escape(w)}\b',s,re.I): continue
        if w not in _c: _c[w]=[re.sub('[ˈˌ]','',tok.phonemize(x,'en-us')).strip() for x in {w,w.capitalize()}]
        hit=0
        for src in _c[w]+(['viː tiː ɐ'] if w=='V T A' else []):
            rx='[ˈˌ]?'+'[ˈˌ]?'.join(re.escape(c) for c in src); o,n=re.subn(r'(?<![^\s,.!?“”])'+rx+r'(?![^\s,.!?:;“”])',t,o); hit+=n
        if not hit: print('  PRON MISS',w,'|',o)
    return o
