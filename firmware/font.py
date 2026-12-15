from PIL import Image,ImageDraw,ImageFont
font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",17)
with open("MediTime/font.h","w") as out:
 print("struct Glyph {unsigned short code; unsigned char width, data[72];};\nstatic const Glyph glyphs[]={",file=out)
 for code in [*range(32,127),*range(192,256),*map(ord,"ĂăĐđĨĩŨũƠơƯư"),*range(0x1ea0,0x1efa)]:
  ch=chr(code)
  im=Image.new("1",(24,24))
  ImageDraw.Draw(im).text((1,2),ch,1,font=font)
  print("{%d,%d,{%s}},"%(code,round(font.getlength(ch))+1,",".join(map(str,im.tobytes()))),file=out)
 print("};",file=out)

small=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",13)
with open("MediTime/footer.h","w") as out:
 print("static const uint8_t footerFont[95][16]={",file=out)
 for code in range(32,127):
  im=Image.new("1",(8,16))
  ImageDraw.Draw(im).text((0,0),chr(code),1,font=small)
  print("{"+",".join(map(str,im.tobytes()))+"},",file=out)
 print("};",file=out)
