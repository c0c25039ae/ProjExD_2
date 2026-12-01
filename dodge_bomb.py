import os
import random
import sys
import time
import pygame as pg


WIDTH, HEIGHT = 1100, 650
DELTA={
    pg.K_UP:(0,-5),
    pg.K_DOWN:(0,5),
    pg.K_LEFT:(-5,0),
    pg.K_RIGHT:(5,0)
}
os.chdir(os.path.dirname(os.path.abspath(__file__)))


def check_bound(rct: pg.Rect) -> tuple[bool,bool]:
    """
    引数:こうかとんRect or 爆弾Rect (not Surface)
    戻り値:横方向・縦方向の判定結果(True:画面内 False:画面外)
    """
    yoko,tate = True,True
    if rct.left < 0 or WIDTH < rct.right:  # 横方向のはみだし判定
        yoko = False
    if rct.top < 0 or HEIGHT < rct.bottom:
        tate = False
    return yoko,tate


def gameover(screen) -> None:
    """
    引数:screen ...pg.display.set_mode()が入っているもの
    戻り値:なし ...表示が終わり次第、動作終了
    """
    
    go_img = pg.Surface((WIDTH,HEIGHT))
    pg.draw.rect(go_img,(0,0,0),(0,0,WIDTH,HEIGHT),)  # 描画
    go_img.set_alpha(200)  # うすくする

    fono = pg.font.Font(None, 80)
    txt = fono.render("Game Over",
                      True,(255,255,255))

    naki_img = pg.transform.rotozoom(pg.image.load("fig/8.png"),0,0.9)
    naki_rct = naki_img.get_rect()
    naki_rct.center = 375,300

    naki2_rct = naki_img.get_rect()
    naki2_rct.center = 775,300

   
    go_img.blit(txt,[425,275])
    go_img.blit(naki_img,naki_rct)
    go_img.blit(naki_img,naki2_rct)
    screen.blit(go_img,(0,0))
    pg.display.update()
    time.sleep(5)
        
    
def init_bb_imgs() -> tuple[list[pg.Surface],list[int]]:
    """
    引数:なし
    戻り値:bb_imgs,bb_accs ...それぞれ爆弾の大きさと速度変化の遷移の数値が格納されているlist
    """
    bb_imgs=[]
    for r in range(1,11):
        bb_img = pg.Surface((20*r,20*r))
        pg.draw.circle(bb_img,(255,0,0),(10*r,10*r),10*r)
        bb_img.set_colorkey((0,0,0))
        bb_imgs.append(bb_img)
    bb_accs = [a for a in range(1,11)]
    return bb_imgs,bb_accs


def get_kk_imgs() -> dict[tuple[int,int],pg.Surface]:
    """
    引数:なし
    戻り値:kk_dict ...8方向に動くとき画像をどの向きにするかを格納した,
    keyが動く方向が入っているtuple,valueが画像の向きを変えるコードが入っているdict
    """
    kk_img = pg.transform.rotozoom(pg.image.load("fig/3.png"), 0, 0.9)
    kk_dict = {
        (0,0):pg.transform.rotozoom(kk_img,0,1.0),
        (5,0):pg.transform.flip(kk_img,True,False),
        (5,-5):pg.transform.rotozoom(kk_img,-45,1.0),
        (0,-5):pg.transform.rotozoom(kk_img,-90,1.0),
        (-5,-5):pg.transform.rotozoom(kk_img,-135,1.0),
        (-5,5):pg.transform.rotozoom(kk_img,-225,1.0),
        (0,5):pg.transform.rotozoom(kk_img,-270,1.0),
        (5,5):pg.transform.rotozoom(kk_img,-135,1.0),
        (-5,0):pg.transform.rotozoom(kk_img,0,1.0)
    }
    return kk_dict


def main():
    pg.display.set_caption("逃げろ！こうかとん")
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    bg_img = pg.image.load("fig/pg_bg.jpg")  

    kk_img = pg.transform.rotozoom(pg.image.load("fig/3.png"), 0, 0.9)
    kk_rct = kk_img.get_rect()
    kk_rct.center = 300, 200

    kk_doct = get_kk_imgs()

    bb_imgs,bb_accs = init_bb_imgs()
    bb_img = pg.Surface((20,20))  # 赤玉づくり
    pg.draw.circle(bb_img,(255,0,0),(10,10),10)  # 描画
    bb_img.set_colorkey((0,0,0))  # 黒い縁消し
    bb_rct = bb_img.get_rect()  # 爆弾の位置設定のやつ
    bb_rct.centerx = random.randint(0,WIDTH)  # 爆弾の初期横座標
    bb_rct.centery = random.randint(0,HEIGHT)  # 爆弾の初期縦座標
    vx,vy= 5,5  # 爆弾の速度
    clock = pg.time.Clock()
    tmr = 0
    while True:
        for event in pg.event.get():
            if event.type == pg.QUIT: 
                return

        if kk_rct.colliderect(bb_rct):  # こうかとんと爆弾が重なったら
            print("ゲームオーバー")
            screen.blit(bg_img, [0, 0]) 
            gameover(screen)
            return  # game over
        screen.blit(bg_img, [0, 0]) 
        key_lst = pg.key.get_pressed()
        sum_mv = [0, 0]
        #if key_lst[pg.K_UP]:
        #    {pg.K_UP:(0,-5)}
        #    sum_mv[1] -= 5
        #if key_lst[pg.K_DOWN]:
        #    sum_mv[1] += 5
        #if key_lst[pg.K_LEFT]:
        #    sum_mv[0] -= 5
        #if key_lst[pg.K_RIGHT]:
        #    sum_mv[0] += 5
        for key,mv in DELTA.items():
            if key_lst[key]:
                sum_mv[0] += mv[0]  # 縦移動量
                sum_mv[1] += mv[1]  # 横移動量

        kk_rct.move_ip(sum_mv)
        if check_bound(kk_rct) != (True,True):  # 4方向どれかしらはみ出ていたら
            kk_rct.move_ip(-sum_mv[0],-sum_mv[1])
        kk_img = kk_doct[tuple(sum_mv)]
        screen.blit(kk_img, kk_rct)

        avx = vx*bb_accs[min(tmr//500,9)]
        avy = vy*bb_accs[min(tmr//500,9)]
        bb_img = bb_imgs[min(tmr//500,9)]
        bb_rct.move_ip(avx,avy)  # 爆弾移動
        yoko,tate = check_bound(bb_rct)
        if not yoko:
            vx *= -1
        if not tate:
            vy *= -1
        screen.blit(bb_img, bb_rct)

        pg.display.update()
        tmr += 1
        clock.tick(50)


if __name__ == "__main__":
    pg.init()
    main()
    pg.quit()
    sys.exit()
