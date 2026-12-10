import javax.swing.ImageIcon;
import javax.swing.JLabel;

public class Images
{
	public static ImageIcon GREEN=new ImageIcon(GameFrame.getSkinPath() + GameFrame.getSkinProperty("upgrade.valid"));
	public static ImageIcon RED=new ImageIcon(GameFrame.getSkinPath() + GameFrame.getSkinProperty("upgrade.invalid"));
	public static ImageIcon TOWER1=new ImageIcon(GameFrame.getSkinPath() + GameFrame.getSkinProperty("tower.1"));
	public static ImageIcon TOWER2=new ImageIcon(GameFrame.getSkinPath() + GameFrame.getSkinProperty("tower.2"));
	public static ImageIcon TOWER3=new ImageIcon(GameFrame.getSkinPath() + GameFrame.getSkinProperty("tower.3"));
	public static ImageIcon TOWER4=new ImageIcon(GameFrame.getSkinPath() + GameFrame.getSkinProperty("tower.4"));
	public static ImageIcon TOWER1S=new ImageIcon(GameFrame.getSkinPath() + GameFrame.getSkinProperty("tower.1.selected"));
	public static ImageIcon TOWER2S=new ImageIcon(GameFrame.getSkinPath() + GameFrame.getSkinProperty("tower.2.selected"));
	public static ImageIcon TOWER3S=new ImageIcon(GameFrame.getSkinPath() + GameFrame.getSkinProperty("tower.3.selected"));
	public static ImageIcon TOWER4S=new ImageIcon(GameFrame.getSkinPath() + GameFrame.getSkinProperty("tower.4.selected"));
	public static ImageIcon BULLET1=new ImageIcon(GameFrame.getSkinPath() + GameFrame.getSkinProperty("tower.1.bullet"));
	public static ImageIcon BULLET2=new ImageIcon(GameFrame.getSkinPath() + GameFrame.getSkinProperty("tower.2.bullet"));
	public static ImageIcon BULLET3=new ImageIcon(GameFrame.getSkinPath() + GameFrame.getSkinProperty("tower.3.bullet"));
	public static ImageIcon BULLET4=new ImageIcon(GameFrame.getSkinPath() + GameFrame.getSkinProperty("tower.4.bullet"));
	public static ImageIcon SELECTION=new ImageIcon(GameFrame.getSkinPath() + GameFrame.getSkinProperty("cursor.valid"));
	public static ImageIcon BADSELECTION=new ImageIcon(GameFrame.getSkinPath() + GameFrame.getSkinProperty("cursor.invalid"));
	public static ImageIcon ENEMY1=new ImageIcon(GameFrame.getSkinPath() + GameFrame.getSkinProperty("enemy.1"));
	public static ImageIcon ENEMY2=new ImageIcon(GameFrame.getSkinPath() + GameFrame.getSkinProperty("enemy.2"));
	public static ImageIcon DL=new ImageIcon(GameFrame.getSkinPath() + GameFrame.getSkinProperty("course.SW"));
	public static ImageIcon DR=new ImageIcon(GameFrame.getSkinPath() + GameFrame.getSkinProperty("course.SE"));
	public static ImageIcon UL=new ImageIcon(GameFrame.getSkinPath() + GameFrame.getSkinProperty("course.NW"));
	public static ImageIcon UR=new ImageIcon(GameFrame.getSkinPath() + GameFrame.getSkinProperty("course.NE"));
	public static ImageIcon VPATH=new ImageIcon(GameFrame.getSkinPath() + GameFrame.getSkinProperty("course.EW"));
	public static ImageIcon HPATH=new ImageIcon(GameFrame.getSkinPath() + GameFrame.getSkinProperty("course.NS"));
	public static ImageIcon CROSS=new ImageIcon(GameFrame.getSkinPath() + GameFrame.getSkinProperty("course.NSEW"));
	public static ImageIcon SPLIT=new ImageIcon(GameFrame.getSkinPath() + GameFrame.getSkinProperty("course.split"));
	public static ImageIcon PORTAL=new ImageIcon(GameFrame.getSkinPath() + GameFrame.getSkinProperty("course.start"));
	public static ImageIcon CASTLE=new ImageIcon(GameFrame.getSkinPath() + GameFrame.getSkinProperty("course.stop"));
	public static ImageIcon MENUBG=new ImageIcon(GameFrame.getSkinPath() + GameFrame.getSkinProperty("background.menu"));
	public static ImageIcon TMENUBG=new ImageIcon(GameFrame.getSkinPath() + GameFrame.getSkinProperty("background.menu.top"));
	public static ImageIcon BIGBG=new ImageIcon(GameFrame.getSkinPath() + GameFrame.getSkinProperty("background"));
	public static ImageIcon LOADSCREEN=new ImageIcon(GameFrame.getSkinPath() + GameFrame.getSkinProperty("background.splash"));
	
	public static void reset()
	{
		GREEN=new ImageIcon(GameFrame.getSkinPath() + GameFrame.getSkinProperty("upgrade.valid"));
		RED=new ImageIcon(GameFrame.getSkinPath() + GameFrame.getSkinProperty("upgrade.invalid"));
		TOWER1=new ImageIcon(GameFrame.getSkinPath() + GameFrame.getSkinProperty("tower.1"));
		TOWER2=new ImageIcon(GameFrame.getSkinPath() + GameFrame.getSkinProperty("tower.2"));
		TOWER3=new ImageIcon(GameFrame.getSkinPath() + GameFrame.getSkinProperty("tower.3"));
		TOWER4=new ImageIcon(GameFrame.getSkinPath() + GameFrame.getSkinProperty("tower.4"));
		TOWER1S=new ImageIcon(GameFrame.getSkinPath() + GameFrame.getSkinProperty("tower.1.selected"));
		TOWER2S=new ImageIcon(GameFrame.getSkinPath() + GameFrame.getSkinProperty("tower.2.selected"));
		TOWER3S=new ImageIcon(GameFrame.getSkinPath() + GameFrame.getSkinProperty("tower.3.selected"));
		TOWER4S=new ImageIcon(GameFrame.getSkinPath() + GameFrame.getSkinProperty("tower.4.selected"));
		BULLET1=new ImageIcon(GameFrame.getSkinPath() + GameFrame.getSkinProperty("tower.1.bullet"));
		BULLET2=new ImageIcon(GameFrame.getSkinPath() + GameFrame.getSkinProperty("tower.2.bullet"));
		BULLET3=new ImageIcon(GameFrame.getSkinPath() + GameFrame.getSkinProperty("tower.3.bullet"));
		BULLET4=new ImageIcon(GameFrame.getSkinPath() + GameFrame.getSkinProperty("tower.4.bullet"));
		SELECTION=new ImageIcon(GameFrame.getSkinPath() + GameFrame.getSkinProperty("cursor.valid"));
		BADSELECTION=new ImageIcon(GameFrame.getSkinPath() + GameFrame.getSkinProperty("cursor.invalid"));
		ENEMY1=new ImageIcon(GameFrame.getSkinPath() + GameFrame.getSkinProperty("enemy.1"));
		ENEMY2=new ImageIcon(GameFrame.getSkinPath() + GameFrame.getSkinProperty("enemy.2"));
		DL=new ImageIcon(GameFrame.getSkinPath() + GameFrame.getSkinProperty("course.SW"));
		DR=new ImageIcon(GameFrame.getSkinPath() + GameFrame.getSkinProperty("course.SE"));
		UL=new ImageIcon(GameFrame.getSkinPath() + GameFrame.getSkinProperty("course.NW"));
		UR=new ImageIcon(GameFrame.getSkinPath() + GameFrame.getSkinProperty("course.NE"));
		VPATH=new ImageIcon(GameFrame.getSkinPath() + GameFrame.getSkinProperty("course.EW"));
		HPATH=new ImageIcon(GameFrame.getSkinPath() + GameFrame.getSkinProperty("course.NS"));
		CROSS=new ImageIcon(GameFrame.getSkinPath() + GameFrame.getSkinProperty("course.NSEW"));
		SPLIT=new ImageIcon(GameFrame.getSkinPath() + GameFrame.getSkinProperty("course.split"));
		PORTAL=new ImageIcon(GameFrame.getSkinPath() + GameFrame.getSkinProperty("course.start"));
		CASTLE=new ImageIcon(GameFrame.getSkinPath() + GameFrame.getSkinProperty("course.stop"));
		MENUBG=new ImageIcon(GameFrame.getSkinPath() + GameFrame.getSkinProperty("background.menu"));
		TMENUBG=new ImageIcon(GameFrame.getSkinPath() + GameFrame.getSkinProperty("background.menu.top"));
		BIGBG=new ImageIcon(GameFrame.getSkinPath() + GameFrame.getSkinProperty("background"));
		LOADSCREEN=new ImageIcon(GameFrame.getSkinPath() + GameFrame.getSkinProperty("background.splash"));
	
	}
}