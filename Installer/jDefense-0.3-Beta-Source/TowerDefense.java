//This class is part of the JDefense game by Aaron Fan and Kurt Nelson. It
//provides the component for all other objects to go into.
//
//It handles:
//Timer for the waves
//Adding new towers
//Loading the graphics
//Adding new enemies
//
//It keeps track of:
//Citizens
//Money
//Current map position 
//Map dimensions
//Enemies and Towers
//Tower Price
//
//Written by Aaron Fan. Licensed under the GNU Public License.

import java.util.*;
import java.awt.*;
import java.awt.event.*;
import javax.swing.*;
import java.io.*;
//import sun.audio.*;

public class TowerDefense extends JLayeredPane implements MouseMotionListener, MouseListener, ActionListener
{
	public static boolean running=false;
	public JLabel citizenLabel, moneyLabel;
	public int citizens, xPos, yPos;
	public Vector<Enemy> enemyList;
	public LinkedList<PathNode> points;
	public UpgradePane upgradePane;
	public Vector<Tower> towers;
	
	private final Integer BGLAYER=new Integer(0);
	private final Integer MAPLAYER=new Integer(1);
	private final Integer TOWERLAYER=new Integer(2);
	private final Integer ENEMYLAYER=new Integer(3);
	private final Integer CASTLELAYER=new Integer(4);
	public final Integer BULLETLAYER=new Integer(5);
	private final Integer MENUBGLAYER=new Integer(6);
	private final Integer MENULAYER=new Integer(7);
	private final Integer SLLAYER=new Integer(8);
	
	private final Integer tower1Price = GameFrame.getIntGameProperty ("tower.1.cost");
	private final Integer tower2Price = GameFrame.getIntGameProperty ("tower.2.cost");
	private final Integer tower3Price = GameFrame.getIntGameProperty ("tower.3.cost");
	private final Integer tower4Price = GameFrame.getIntGameProperty ("tower.4.cost");
	private final Integer numOfEnemies = GameFrame.getIntGameProperty ("enemy.number");
	
	private JPanel statPane;
	private JButton[] buttons;
	private boolean clicked, intersecting, enemyImage, sendOff;
	private JLabel selection, waveLabel, timeLabel, quoteWave, quoteTime, quoteMoney, quoteCitizens, background, menu, tMenu, loadScreen;
	private int waveInt, towerType, timeLeft, money, width, height, dragX, dragY, ends;
	private javax.swing.Timer eDispatch;
	private char[][] map;
	private JLabel[][] pathImages;
	private String filename;
	
	public TowerDefense(char[][] m, LinkedList<PathNode> p, int w, int h, int e)
	{
		System.gc();
		map=m;
		points=p;
		height=h;
		width=w;
		ends=e;
		
		loadScreen=new JLabel(Images.LOADSCREEN);
		add(loadScreen, SLLAYER);
		loadScreen.setBounds(0,0,770, 610);
		loadScreen.setName("N");
		loadScreen.setVisible(true);
		
		enemyList=new Vector<Enemy>();
		
		upgradePane=new UpgradePane(this);

		eDispatch=new javax.swing.Timer(1000, this);
		eDispatch.setActionCommand("eT");
		
		buttons=new JButton[6];
				
		buttons[0]=new JButton("Send Next Wave");
		buttons[0].setName("N");
		buttons[0].setVerticalTextPosition(SwingConstants.BOTTOM);
		buttons[0].setHorizontalTextPosition(SwingConstants.CENTER);
		buttons[0].setMargin(new Insets(0,0,0,0));
		buttons[0].setIconTextGap(0);
		buttons[0].setActionCommand("e");
		buttons[0].setMnemonic(KeyEvent.VK_Q);
		buttons[0].setBounds(650,500,110,60);
			
		buttons[1]=new JButton(tower1Price+" MU");
		buttons[1].setName("N");
		buttons[1].setVerticalTextPosition(SwingConstants.BOTTOM);
		buttons[1].setHorizontalTextPosition(SwingConstants.CENTER);
		buttons[1].setMargin(new Insets(0,0,0,0));
		buttons[1].setIconTextGap(0);
		buttons[1].setActionCommand("b1");
		buttons[1].setBounds(430,500,50,60);
		buttons[1].setOpaque(true);
		
		buttons[2]=new JButton(tower2Price+" MU");
		buttons[2].setName("N");
		buttons[2].setVerticalTextPosition(SwingConstants.BOTTOM);
		buttons[2].setHorizontalTextPosition(SwingConstants.CENTER);
		buttons[2].setMargin(new Insets(0,0,0,0));
		buttons[2].setIconTextGap(0);
		buttons[2].setActionCommand("b2");
		buttons[2].setBounds(485,500,50,60);
		buttons[2].setOpaque(true);
		
		buttons[3]=new JButton(tower3Price+" MU");
		buttons[3].setName("N");
		buttons[3].setVerticalTextPosition(SwingConstants.BOTTOM);
		buttons[3].setHorizontalTextPosition(SwingConstants.CENTER);
		buttons[3].setMargin(new Insets(0,0,0,0));
		buttons[3].setIconTextGap(0);
		buttons[3].setActionCommand("b3");
		buttons[3].setBounds(540,500,50,60);
		buttons[3].setOpaque(true);
		
		buttons[4]=new JButton(tower4Price+" MU");
		buttons[4].setName("N");
		buttons[4].setVerticalTextPosition(SwingConstants.BOTTOM);
		buttons[4].setHorizontalTextPosition(SwingConstants.CENTER);
		buttons[4].setMargin(new Insets(0,0,0,0));
		buttons[4].setIconTextGap(0);
		buttons[4].setActionCommand("b4");
		buttons[4].setBounds(595,500,50,60);
		buttons[4].setOpaque(true);
		
		buttons[5]=new JButton("LOADING");
		buttons[5].setName("N");
		buttons[5].setBounds(340, 400, 100, 30);
		buttons[5].addActionListener(this);
		buttons[5].setVisible(true);
		buttons[5].setEnabled(false);
		buttons[5].setActionCommand("Start");
		add(buttons[5], new Integer(9));
      
		loadManager.execute();
		
		for (int x=0; x<5; x++)
		{
			add(buttons[x],MENULAYER);
			buttons[x].addActionListener(this);
		}
		
		addMouseMotionListener(this);
		addMouseListener(this);
		
		add(upgradePane, MENULAYER);
		
		Thread em=new EnemyManager(this);
		em.start();
	}
	
	SwingWorker loadManager=new SwingWorker<Integer,Void>()
	{
		public Integer doInBackground()
		{
			try
			{/*
				System.out.println("ho");
				AudioData gameMusic1=new AudioStream(new FileInputStream("IntoTheOcean.wav")).getData();
	 		    ContinuousAudioDataStream gameMusicLoop1=new ContinuousAudioDataStream(gameMusic1);
	 		    AudioPlayer.player.start(gameMusicLoop1);
				
				AudioDataStream music=new AudioDataStream(new AudioStream(new FileInputStream(
		        "IntoTheOcean.wav")).getData());
				AudioPlayer.player.start(music);
			}
			catch (Exception w) { System.out.println(w.getMessage());}*/
		
			towers=new Vector<Tower>();

			waveInt=GameFrame.getIntGameProperty("game.wave.starting");
			towerType=0;
			timeLeft=GameFrame.getIntGameProperty("game.wave.time");
			citizens=GameFrame.getIntGameProperty("game.citizens")*ends;
			money=GameFrame.getIntGameProperty("game.money")*points.size();
			pathImages=new JLabel[width][height];
			
			clicked=false;
			intersecting=false;
			enemyImage=true;
			sendOff=false;
			
			if (points.size()>0)
			{
				xPos=points.getFirst().getValue().x*35-385;
				yPos=points.getFirst().getValue().y*35-295;
			}
			else
			{
				xPos=width/2;
				yPos=height/2;
			}
			
			upgradePane.setBounds(10,493,400,120);
			upgradePane.setName("N");
			upgradePane.setOpaque(false);
			
			background=new JLabel();
			background.setBounds(0,0,770, 490);
			background.setName("N");
			add(background, BGLAYER);
			
			menu=new JLabel();
			menu.setBounds(0, 490, 770, 160);
			menu.setName("N");
			add(menu, MENUBGLAYER);
			
			tMenu=new JLabel();
			tMenu.setBounds(525, 0, 245, 70);
			tMenu.setName("N");
			add(tMenu, MENUBGLAYER);

			JPanel wavePanel, timePanel, citizenPanel, moneyPanel;
			
			selection=new JLabel();
			selection.setBounds(0,0,35,35);
			selection.setName("N");
			add(selection, SLLAYER);
			selection.setVisible(false);
			
			timeLabel=new JLabel("20");
			timeLabel.setAlignmentX(Component.CENTER_ALIGNMENT);
			timeLabel.setFont(new Font("timesroman", Font.BOLD, 24));
			timeLabel.setForeground(Color.YELLOW);
			
			quoteTime=new JLabel("Wave in:");
			quoteTime.setAlignmentX(Component.CENTER_ALIGNMENT);
			quoteTime.setFont(new Font("timesroman", Font.PLAIN, 14));
			quoteTime.setForeground(Color.BLACK);
			
			timePanel=new JPanel();
			timePanel.setLayout(new BoxLayout(timePanel, BoxLayout.Y_AXIS));
			timePanel.add(quoteTime);
			timePanel.add(timeLabel);
			timePanel.setBounds(540, 0, 50, 50);
			timePanel.setOpaque(false);
			timePanel.setName("N");
			add(timePanel, MENULAYER);
			
			citizenLabel=new JLabel(Integer.toString(citizens));
			citizenLabel.setAlignmentX(Component.CENTER_ALIGNMENT);
			citizenLabel.setFont(new Font("timesroman", Font.BOLD, 24));
			citizenLabel.setForeground(Color.BLUE);

			quoteCitizens=new JLabel("Citizens");
			quoteCitizens.setAlignmentX(Component.CENTER_ALIGNMENT);
			quoteCitizens.setFont(new Font("timesroman", Font.PLAIN, 14));
			quoteCitizens.setForeground(Color.BLACK);
			
			citizenPanel=new JPanel();
			citizenPanel.setLayout(new BoxLayout(citizenPanel, BoxLayout.Y_AXIS));
			citizenPanel.add(quoteCitizens);
			citizenPanel.add(citizenLabel);
			citizenPanel.setBounds(590, 0, 50, 50);
			citizenPanel.setOpaque(false);
			citizenPanel.setName("N");
			add(citizenPanel, MENULAYER);
			
			waveLabel=new JLabel(Integer.toString(waveInt));
			waveLabel.setAlignmentX(Component.CENTER_ALIGNMENT);
			waveLabel.setFont(new Font("timesroman", Font.BOLD, 24));
			waveLabel.setForeground(Color.RED);
			
			quoteWave=new JLabel("Wave");
			quoteWave.setAlignmentX(Component.CENTER_ALIGNMENT);
			quoteWave.setFont(new Font("timesroman", Font.PLAIN, 14));
			quoteWave.setForeground(Color.BLACK);
			
			wavePanel=new JPanel();
			wavePanel.setLayout(new BoxLayout(wavePanel, BoxLayout.Y_AXIS));
			wavePanel.add(quoteWave);
			wavePanel.add(waveLabel);
			wavePanel.setBounds(635, 0, 50, 50);
			wavePanel.setOpaque(false);
			wavePanel.setName("N");
			add(wavePanel, MENULAYER);
			
			moneyLabel=new JLabel(Integer.toString(money));
			moneyLabel.setAlignmentX(Component.CENTER_ALIGNMENT);
			moneyLabel.setFont(new Font("timesroman", Font.BOLD, 24));
			moneyLabel.setForeground(Color.GREEN);
						
			quoteMoney=new JLabel("Money Units");
			quoteMoney.setAlignmentX(Component.CENTER_ALIGNMENT);
			quoteMoney.setFont(new Font("timesroman", Font.PLAIN, 14));
			quoteMoney.setForeground(Color.BLACK);
			
			moneyPanel=new JPanel();
			moneyPanel.setLayout(new BoxLayout(moneyPanel, BoxLayout.Y_AXIS));
			moneyPanel.add(quoteMoney);
			moneyPanel.add(moneyLabel);
			moneyPanel.setBounds(625, 0, 190, 50);
			moneyPanel.setOpaque(false);
			moneyPanel.setName("N");
			add(moneyPanel, MENULAYER);
			
			renderMap();
			}
			catch(Exception e){e.printStackTrace();
			}

			return 0;
		}
		
		public void done()
		{
			buttons[5].setText("Start");
			buttons[5].setEnabled(true);
		}
	};
	
	public void renderMap()
	{
		buttons[0].setIcon(Images.ENEMY1);
		buttons[1].setIcon(Images.TOWER1);
		buttons[2].setIcon(Images.TOWER2);
		buttons[3].setIcon(Images.TOWER3);
		buttons[4].setIcon(Images.TOWER4);
		loadScreen.setIcon(Images.LOADSCREEN);
		
		selection.setIcon(Images.SELECTION);
		background.setIcon(Images.BIGBG);
		menu.setIcon(Images.MENUBG);
		tMenu.setIcon(Images.TMENUBG);
				
		for (int y=0; y<height; y++)
		for (int x=0; x<width; x++)
		{
			switch(map[x][y])
			{
				case '#':
					if (pathImages[x][y]==null)
					{
						pathImages[x][y]=new JLabel();
						add(pathImages[x][y], MAPLAYER);
					}
					pathImages[x][y].setIcon(Images.CROSS);
					pathImages[x][y].setBounds(35*x-xPos, 35*y-yPos, 35, 35);
					if (35*x-xPos<-35||35*x-xPos>770||35*y-yPos<-35||35*y-yPos>490)
						pathImages[x][y].setVisible(false);
					break;
				case '=':
					if (pathImages[x][y]==null)
					{
						pathImages[x][y]=new JLabel();
						add(pathImages[x][y], MAPLAYER);
					}
					pathImages[x][y].setIcon(Images.HPATH);
					pathImages[x][y].setBounds(35*x-xPos, 35*y-yPos, 35, 35);
					if (35*x-xPos<-35||35*x-xPos>770||35*y-yPos<-35||35*y-yPos>490)
						pathImages[x][y].setVisible(false);
					break;
				case '|':
					if (pathImages[x][y]==null)
					{
						pathImages[x][y]=new JLabel();
						add(pathImages[x][y], MAPLAYER);
					}
					pathImages[x][y].setIcon(Images.VPATH);
					pathImages[x][y].setBounds(35*x-xPos, 35*y-yPos, 35, 35);
					if (35*x-xPos<-35||35*x-xPos>770||35*y-yPos<-35||35*y-yPos>490)
						pathImages[x][y].setVisible(false);
					break;
				case '7':
					if (pathImages[x][y]==null)
					{
						pathImages[x][y]=new JLabel();
						add(pathImages[x][y], MAPLAYER);
					}
					pathImages[x][y].setIcon(Images.DL);
					pathImages[x][y].setBounds(35*x-xPos, 35*y-yPos, 35, 35);
					if (35*x-xPos<-35||35*x-xPos>770||35*y-yPos<-35||35*y-yPos>490)
						pathImages[x][y].setVisible(false);
					break;
				case 'r':
					if (pathImages[x][y]==null)
					{
						pathImages[x][y]=new JLabel();
						add(pathImages[x][y], MAPLAYER);
					}
					pathImages[x][y].setIcon(Images.DR);
					pathImages[x][y].setBounds(35*x-xPos, 35*y-yPos, 35, 35);
					if (35*x-xPos<-35||35*x-xPos>770||35*y-yPos<-35||35*y-yPos>490)
						pathImages[x][y].setVisible(false);
					break;
				case 'J':
					if (pathImages[x][y]==null)
					{
						pathImages[x][y]=new JLabel();
						add(pathImages[x][y], MAPLAYER);
					}
					pathImages[x][y].setIcon(Images.UL);
					pathImages[x][y].setBounds(35*x-xPos, 35*y-yPos, 35, 35);
					if (35*x-xPos<-35||35*x-xPos>770||35*y-yPos<-35||35*y-yPos>490)
						pathImages[x][y].setVisible(false);
					break;
				case 'L':
					if (pathImages[x][y]==null)
					{
						pathImages[x][y]=new JLabel();
						add(pathImages[x][y], MAPLAYER);
					}
					pathImages[x][y].setIcon(Images.UR);
					pathImages[x][y].setBounds(35*x-xPos, 35*y-yPos, 35, 35);
					if (35*x-xPos<-35||35*x-xPos>770||35*y-yPos<-35||35*y-yPos>490)
						pathImages[x][y].setVisible(false);
					break;
				case 'S':
					if (pathImages[x][y]==null)
					{
						pathImages[x][y]=new JLabel();
						add(pathImages[x][y], CASTLELAYER);
					}
					pathImages[x][y].setIcon(Images.PORTAL);
					pathImages[x][y].setBounds(35*x-xPos, 35*(y-1)-yPos, 35, 70);
					if (35*x-xPos<-35||35*x-xPos>770||35*(y-1)-yPos<-70||35*(y-1)-yPos>490)
						pathImages[x][y].setVisible(false);
					break;
				case 'E':
					if (pathImages[x][y]==null)
					{
						pathImages[x][y]=new JLabel();
						add(pathImages[x][y], CASTLELAYER);
					}
					pathImages[x][y].setIcon(Images.CASTLE);
					pathImages[x][y].setBounds(35*x-xPos, 35*(y-1)-yPos, 35, 70);
					if (35*x-xPos<-35||35*x-xPos>770||35*(y-1)-yPos<-70||35*(y-1)-yPos>490)
						pathImages[x][y].setVisible(false);
					break;
				case 'Y':
					if (pathImages[x][y]==null)
					{
						pathImages[x][y]=new JLabel();
						add(pathImages[x][y], MAPLAYER);
					}
					pathImages[x][y].setIcon(Images.SPLIT);
					pathImages[x][y].setBounds(35*x-xPos, 35*y-yPos, 35, 35);
					if (35*x-xPos<-35||35*x-xPos>770||35*y-yPos<-35||35*y-yPos>490)
						pathImages[x][y].setVisible(false);
					break;
			}			
		}
		
		Component[] comps=getComponents();
		for (int x=0; x<comps.length; x++)
		{
			if (comps[x] instanceof Tower)
			{
				Tower blah=(Tower)comps[x];
				blah.setImage();
			}	
		}
	}
	
	public void actionPerformed(ActionEvent evt)
	{
		if (evt.getActionCommand().equals("Start"))
		{
			loadScreen.setVisible(false);
			remove(loadScreen);
			validate();
			running=true;
			eDispatch.start();
			buttons[5].setVisible(false);
			remove(buttons[5]);
		}
		
		else if (evt.getActionCommand().charAt(0)=='b'&&running)
		{
			clicked=true;
			towerType=((int)evt.getActionCommand().charAt(1))-48;
		}
		
		else if (evt.getActionCommand().charAt(0)=='e'&&running)
		{
			if (evt.getActionCommand().length()>1&&timeLeft>-1)
			{
				timeLabel.setText(Integer.toString(timeLeft));
				timeLeft--;
			}
			else
			{
				Enemy enemy;

				Iterator<PathNode> iter=points.iterator();
				PathNode portal;
				for (int y=0; y<points.size(); y++)
				{
					portal=iter.next();
					for (int x=0; x<numOfEnemies; x++)
					{
						enemy=new Enemy(portal, x, waveInt, portal.getValue().x, portal.getValue().y, this);
						enemy.setBounds(portal.getValue().x*35-xPos, portal.getValue().y*35-yPos, 35, 35);
						if (portal.getValue().x*35-xPos<-35||portal.getValue().x*35-xPos>770||portal.getValue().y*35-yPos<-35||portal.getValue().y*35-yPos>490)
							enemy.setVisible(false);
						else
							enemy.setVisible(true);
						addEnemy(enemy);
					}
				}
					
				timeLeft=20;
				waveInt++;
				waveLabel.setText(Integer.toString(waveInt));
				timeLabel.setText(Integer.toString(timeLeft));
			}
		}
	}
	
	public synchronized void shiftMap(int xChange, int yChange)
	{
		Component[] comps=getComponents();
		for (int x=0; x<comps.length; x++)
		{
			if (comps[x].getName()==null)
			{
				comps[x].setLocation(comps[x].getX()+xChange, comps[x].getY()+yChange);
				if (comps[x].getX()+xChange<-35||comps[x].getX()+xChange>770||comps[x].getY()+yChange<-35||comps[x].getY()+yChange>490)
					comps[x].setVisible(false);
				else
					comps[x].setVisible(true);
			}	
		}
	}
		
	private synchronized void addEnemy(Enemy e)
	{
		try
		{
			add(e, ENEMYLAYER);
			enemyList.add(e);
		}
		catch(Exception ex){}
	}
	
	public void mousePressed(MouseEvent e)
	{
		dragX=e.getX();
		dragY=e.getY();
	}
	
	public void mouseDragged(MouseEvent e)
	{
		int changeX=(e.getX()-dragX);
		int changeY=(e.getY()-dragY);
		xPos-=changeX;
		yPos-=changeY;
		shiftMap(changeX, changeY);
		dragX=e.getX();
		dragY=e.getY();	
	}
	
	public void mouseMoved(MouseEvent e)
	{
		Point temp=new Point(0, 0);
		if (clicked)
		{
			selection.setVisible(true);
			intersecting=intersectsPath(e.getX()-16, e.getY()-16)||intersectsTower(e.getX()-16, e.getY()-16);
			
			
			switch(towerType)
			{
				case 1:
					if (intersecting||money<tower1Price)
					{
						intersecting=true;
					}
					break;
				case 2:
					if (intersecting||money<tower2Price)
					{
						intersecting=true;
					}
					break;
				case 3:
					if (intersecting||money<tower3Price)
					{
						intersecting=true;
					}
					break;
				case 4:
					if (intersecting||money<tower4Price)
					{
						intersecting=true;
					}
					break;
			}
			
			
			if (intersecting)
				selection.setIcon(Images.BADSELECTION);
			else
				selection.setIcon(Images.SELECTION);
			selection.setLocation(e.getX()-16, e.getY()-16);
		}
	}
		
	public void mouseClicked(MouseEvent e)
	{
		if (clicked)
		{
			selection.setVisible(false);
			boolean temp=true;
			if (!intersecting)
			{
				Tower newTower=new Tower(towerType, e.getX()-16, e.getY()-16, this);
				newTower.setBounds(e.getX()-16, e.getY()-16,35,35);
				newTower.setPreferredSize(new Dimension(35,35));
				newTower.addActionListener(upgradePane);
				
				add(newTower,TOWERLAYER);
				towers.add(newTower);
				
				upgradePane.actionPerformed(new ActionEvent(newTower, 0, null));
				
				switch(towerType)
				{
					case 1:
						changeMoney(-tower1Price);
						break;
					case 2:
						changeMoney(-tower2Price);
						break;
					case 3:
						changeMoney(-tower3Price);
						break;
					case 4:
						changeMoney(-tower4Price);
						break;
				}
			}
			clicked=false;
		}
		else
			upgradePane.unselectTower();
	}
	
	//dammit inefficient. needs more cowbell.
	//On second thougth, its alright.
	//Recursively traverses paths to see if the new tower being placed will 
	//intersect any paths.
	private boolean intersectsPath(int x, int y)
	{
		Iterator<PathNode> it=points.iterator();
		PathNode path;
		
		boolean bad=((x<0)||(x>675)||(y<0)||(y>455)||(x>490&&y<70));
		for (int z=0; z<points.size()&&!bad; z++)
		{
			path=it.next();
			bad=intPathHelp(path, x, y);
		}
		return bad;
	}
	
	private boolean intPathHelp(PathNode cur, int x, int y)
	{
		if (cur.next()==null)
			return false;
		if (x<Math.max(cur.next().getValue().x*35-xPos-3, cur.getValue().x*35-xPos+33)&&(x+33)>Math.min(cur.next().getValue().x*35-xPos, cur.getValue().x*35-xPos)&&
			y<Math.max(cur.next().getValue().y*35-yPos-3, cur.getValue().y*35-yPos+33)&&(y+33)>Math.min(cur.next().getValue().y*35-yPos, cur.getValue().y*35-yPos))
			return true;
		
		for (int z=0; z<cur.ends(); z++)		
			if (intPathHelp(cur.next(z), x, y))
				return true;
		return false;
	}
	
	private boolean intersectsTower(int x, int y)
	{
		Point a=null;
		for (int z=0; z<towers.size(); z++)
		{
			a=towers.get(z).getLocation(a);
			if (Math.abs(a.y-y)<35&&Math.abs(a.x-x)<35)
				return true;
		}
		return false;
	}
	
	public synchronized void changeMoney(int change)
	{
		money+=change;
		upgradePane.updateButtons();
		moneyLabel.setText(Integer.toString(money));
	}
	
	public int getMoney()
	{
		return money;
	}

	public void endGame()
	{
		eDispatch.stop();
		JLabel youLose=new JLabel("You Lose Noob");
		youLose.setName("N");
		youLose.setBounds(290, 200, 200, 100);
		youLose.setFont(new Font("timesroman", Font.BOLD, 24));
		add(youLose, new Integer(9));
		running=false;
	}
	
	public void mouseEntered(MouseEvent e) {}
	public void mouseExited(MouseEvent e) {}
	public void mouseReleased(MouseEvent e) {}
}