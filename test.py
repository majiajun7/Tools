# property两种使用方式
# 第一种方式
# class Test:
#     def __init__(self):
#         self.__age = 18
#
#     def get_age(self): return self.__age
#
#     def set_age(self, value): self.__age = value
#
#     age = property(get_age, set_age)
# 第二种方式
# class Test:
#     def __init__(self): self.__age = 18
#
#     @property
#     def age(self): return self.__age
#
#     @age.setter
#     def age(self, value): self.__age = value
import sys

# 设置只读属性
# class Test:
#     def __setattr__(self, key, value):
#         # 当新增或修改一个实例方法时，都会调用这个魔法方法
#         if key == "age" and key in self.__dict__.keys():
#             print("禁止修改，该属性为只读")
#         else:
#             self.__dict__[key] = value


# 函数装饰器
# def check(func):
#     def inner():
#         print("预处理...")
#         func()
#     return inner
#
#
# @check
# def test():
#     print("我是一段文字")


# 类装饰器
# class Check:
#     def __init__(self, func):
#         self.func = func
#
#     def __call__(self, *args, **kwargs):
#         print("预处理...")
#         self.func()
#
#
# @Check
# def test():
#     print("我是一段文字")
# import win32com.client


# speaker = win32com.client.Dispatch("SAPI.SpVoice")
# speaker.Speak("I Love You")


# class Calculator:
#     def __init__(self):
#         self.__num = 0
#
#     def check(func):
#         def inner(self, n):
#             if not isinstance(n, int):
#                 raise TypeError
#             return func(self, n)
#
#         return inner
#
#     def create_decorator(word):
#         def speak(func):
#             def inner(self, n):
#                 speaker = win32com.client.Dispatch("SAPI.SpVoice")
#                 speaker.Speak(word + str(n))
#                 return func(self, n)
#
#             return inner
#
#         return speak
#
#     @staticmethod
#     def speak(word):
#         speaker = win32com.client.Dispatch("SAPI.SpVoice")
#         speaker.Speak(word)
#
#     @check
#     @create_decorator("加上")
#     def jia(self, n):
#         self.__num += n
#         return self
#
#     @check
#     @create_decorator("减去")
#     def jian(self, n):
#         self.__num -= n
#         return self
#
#     @check
#     @create_decorator("乘以")
#     def cheng(self, n):
#         self.__num *= n
#         return self
#
#     @check
#     @create_decorator("除以")
#     def chu(self, n):
#         self.__num /= n
#         return self
#
#     def show(self):
#         self.speak("等于%d" % self.__num)
#         return self


# class Test:
#
#     def __str__(self): return "str"
#
#     def __repr__(self): return "repr"
#
#     def __call__(self, *args, **kwargs):
#         print(args, kwargs)


# 偏函数
# from functools import partial
#
#
# def print_(type_, color):
#     print("我是%s类型，%s颜色" % (type_, color))
#
#
# nameF = partial(print_, "马类")
# nameF("红色")
# nameF("黑色")
# nameF("绿色")


# 偏函数(类)
# class Factory:
#     def __init__(self, type_):
#         self.type = type_
#
#     def __call__(self, color):
#         print("我是%s类型，%s颜色" % (self.type, color))
#
#
# nameF = Factory("马类")
# nameF("黑色")
# nameF("红色")
# nameF("白色")

# 对象的索引操作
# class Test:
#     def __init__(self):
#         self.cache = {}
#
#     def __setitem__(self, key, value):
#         self.cache[key] = value
#
#     def __getitem__(self, item):
#         return self.cache[item]
#
#     def __delitem__(self, key):
#         del self.cache[key]
#
#
# run = Test()
# run["name"] = "mjj"
# print(run["name"])
# del run["name"]


# 对象切片操作
# class Test:
#     def __init__(self):
#         self.cache = []
#
#     def __setitem__(self, key, value):
#         self.cache[key] = value
#
#
# run = Test()
# run["123"] = 123
# print(run.cache)


# 对象运算符操作
# class Test:
#     def __init__(self, age, height):
#         self.age = age
#         self.height = height
#
#     def __eq__(self, other):
#         return self.age == other.age
#
#     def __ne__(self, other):
#         return self.age != other.age
#
#     def __gt__(self, other):
#         return self.age > other.age
#
#     def __lt__(self, other):
#         return self.age < other.age
#
#
# run = Test(20, 170)
# run1 = Test(30, 170)
# print(run < run1)


# 定义实例的布尔值
# class Test:
#     def __init__(self, age):
#         self.age = age
#
#     def __bool__(self):
#         return self.age >= 18
#
#
# run = Test(18)
# if run:
#     print("我被输出啦")

# 使对象支持被遍历操作，第一种方式
# class Test:
#     def __init__(self):
#         self.pet = ["猫", "狗", "老鼠"]
#         self.__num = -1
#
#     def __getitem__(self, item):
#         self.__num += 1
#         if self.__num > len(self.pet):
#             raise StopIteration
#
#         return self.pet[self.__num]
#
#
# run = Test()
# for i in run:
#     print(i)

# 使对象支持遍历操作，第二种方式
# class Test:
#     def __init__(self):
#         self.pet = ["猫", "狗", "老鼠"]
#         self.__num = -1
#
#     def __iter__(self):  # iter方法优先于getitem方法
#         self.__num = -1  # 重置迭代器计数变量，使其可以多次迭代。
#         return iter(["猫", "狗", "老鼠"]) # 返回一个支持迭代的对象，使用遍历操作时将自动调用该对象的__next__方法。
#         # return self  # 在当前对象自定义__next__方法后，返回对象本身，同样支持被迭代。
#
#     def __next__(self):
#         self.__num += 1
#         if self.__num > len(self.pet) - 1:
#             raise StopIteration
#         return self.pet[self.__num]
#
#
# run = Test()
# for i in run:
#     print(i)

# 描述器的使用
# class Age:
#     def __get__(self, instance, owner):
#         return instance.k
#
#     def __set__(self, instance, value):
#         if not (1 < value < 100):
#             raise ValueError("非法年龄")
#         instance.k = value
#
#     def __delete__(self, instance):
#         del instance.k
#
#
# class Test:
#     age = Age()
#
#     def __init__(self):
#         self.age = 80
#         print(self.__dict__)  # 资料描述器优先级 > 实例属性
#
#     def get_age(self):
#         return self.age
#
#
# run = Test()
# print(run.get_age())
# run1 = Test()
# run1.age = 20
# print(run.get_age())
# print(run1.get_age())
# 查看对象引用计数器
# class Test:
#     pass
#
#
# run = Test()
# print(sys.getrefcount(run))


111222