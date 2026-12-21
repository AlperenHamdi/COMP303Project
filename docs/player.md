# Oyuncu ve Hareket Modülü

## Dosyalar
- `engine/player.py`: Oyuncunun konumu (x, y), bakış açısı ve hız ayarları.
- `engine/movement.py`: Hareket hesabı ve duvar çarpışması. Pygame kullanmaz.
- `engine/input_handler.py`: Klavye/mouse girdisini hareket niyetine çevirir.
- `game.py`: Oyun döngüsü. `run_game(level_path)` ile istenen level açılır.
- `tests/test_movement.py`: Hareket ve çarpışma testleri.

## Çalıştırma
    python game.py

## Koordinat sistemi
- x, y hücre birimindedir (2.5 = 3. hücrenin ortası).
- Açı radyandır; 0 = sağa (+x), pi/2 = aşağı (+y).
- Level JSON'undaki angle derece kabul edilir ve radyana çevrilir.

## Kontroller
| Mod | Hareket | Dönme |
|---|---|---|
| FPS | W A S D | Mouse |
| Klasik | Yukarı / Aşağı ok | Sol / Sağ ok |

ESC mouse'u serbest bırakır, pencereye tıklamak tekrar kilitler.
C tuşu oyun sırasında FPS ve klasik mod arasında geçiş yapar.
Shift basılıyken oyuncu 1.7 kat hızlı koşar. FPS modunda Q/E ile klavyeden de dönülebilir.

## Tasarım kararları
- **Hız delta time ile çarpılır**, böylece oyun her FPS'te aynı hızda ilerler.
- **Çapraz hareket normalize edilir**, W+D ile daha hızlı gidilmez.
- **x ve y çarpışması ayrı kontrol edilir**, oyuncu duvara takılmak yerine duvar boyunca kayar.
- **Girdi ile hareket ayrıdır**: movement.py hangi tuşa basıldığını bilmez. Bu yüzden yeni bir kontrol modu eklemek kolaydır ve testler pencere açmadan çalışır.
- **Oyun döngüsü game.py'dedir**, main.py editöre bırakılmıştır. Editör, Play için `run_game()` fonksiyonunu çağırabilir.
- **Hareket adımı sınırlıdır (MAX_DT = 0.1 s)**: oyun takılsa bile oyuncu tek karede çok ilerleyip ince bir duvarın arkasına geçemez.

## Kullanım
    player = Player(2.5, 2.5)
    forward, strafe, turn = input_handler.get_intent(player, dt)
    player.rotate(turn)
    move_player(player, level["map"], forward, strafe, dt)

## Testler
    python -m pytest -v