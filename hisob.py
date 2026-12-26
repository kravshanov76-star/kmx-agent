def qoshish(a, b):
    """Ikki sonni qo'shadi va natijani qaytaradi"""
    return a + b

if __name__ == "__main__":
    # Test
    import sys
    if len(sys.argv) == 3:
        try:
            x = float(sys.argv[1])
            y = float(sys.argv[2])
            print(qoshish(x, y))
        except ValueError:
            print("Iltimos, sonlarni kiriting")
    else:
        print("Foydalanish: python3 hisob.py <son1> <son2>")
