# telefonlar = {
#    'ali':'iphone x',
#    'vali':'galaxy s9',
#    'olim':'mi 10 pro',
#    'orif':'nokia 3310',
#    'hamida':'galaxy s9',
#    'maryam':'huawei p30',
#    'tohir':'iphone x',
#    'umar':'iphone x'
#    }

# for y in set(telefonlar.values()):
#     print(y)

# car0 = {
#     'model':'lacetti',
#     'rang':'oq',
#     'yil':2018,
#     'narh':13000,
#     'km':50000,
#     'korobka':'avtomat'
#     }
# car1 = {
#     'model':'nexia 3',
#     'rang':'qora',
#     'yil':2015,
#     'narh':9000,
#     'km':89000,
#     'korobka':'mexanika'
#     }
# car2 = {
#     'model':'gentra',
#     'rang':'qizil',
#     'yil':2019,
#     'narh':15000,
#     'km':20000,
#     'korobka':'mexanika'
#     }

# cars=[car0,car1,car2]
# for x in cars:
#     print(x)

# dasturchilar = {
#     'ali':['python','c++'],
#     'vali':['html','css','js'],
#     'hasan':['php','sql'],
#     'husan':['python','php'],
#     'maryam':['c++','c#']
#     }

# for x in dasturchilar.values():
#     for y in x:
#         print(y)



# hamkasblar = {
#     'ali':{'familiya':'valiyev',
#            'tyil':1995,
#            'malumot':'oliy',
#            'tillar':['python','c++']
#            },
#     'vali':{'familiya':'aliyev',
#             'tyil':2001,
#             'malumot':"o'rta-maxsus",
#             'tillar':['html', 'css', 'js']},
#     'hasan':{'familiya':'husanov',
#              'tyil':1999,
#              'malumot':'maxsus',
#              'tillar':['python','php']}
#     } 

# for x,y in hamkasblar.items():
#     for z in y['tillar']:
#         print(z)

# x = 1 
# while x <=6:
#     x=x+1
#     print(x)

# ishora = True
# while ishora:
#     qiymat = input('son'
#     ')
#     if qiymat == 'exit':
#         ishora = False
#     else:
#         print(float(qiymat)**2)





# BREAK OPERATORI 


savol = "Istalgan son kiriting "
savol += "(dasturni to'xtatish uchun 'exit' deb yozing): "

while True: # abadiy tsikl
    qiymat = input(savol)
    if qiymat == 'exit':
        break # tsiklni to'xtatish
    else:
        print(float(qiymat)**2)









































