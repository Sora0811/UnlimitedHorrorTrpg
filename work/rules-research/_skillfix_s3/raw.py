import io,re
p='Resource/資源/稱號/流派/肉搏流派/哈迪倫暗殺術/index.html'
html=io.open(p,encoding='utf-8').read()
i=html.find('頸部錯位')
j=html.find('旋轉火花',i)
print(html[i-600:j+200])
