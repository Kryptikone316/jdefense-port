//This class is part of the JDefense game by Aaron Fan and Kurt Nelson. It
//provides the towers' logic and functionality. 
//
//It handles
//Finding enemies in range
//decreasing enemy health
//upgrading itself
//selling itself & resale value
//
//Written by Aaron Fan. Licensed under the GNU Public License.

import javax.swing.JButton;
import javax.swing.ImageIcon;
import java.awt.event.ActionEvent;
import java.awt.event.ActionListener;
import java.awt.Point;

public class Tower extends JButton implements Runnable, ActionListener 
{
	private int type, speed, range, damage, changeSpeed, changeRange, changeDamage;
	private int[][] upgradeCosts=new int[3][5];
	private int[] upgradeLevel=new int[3];
	private Bullet bullet;
	private TowerDefense parent;
	private boolean alive=true;
	private int moneyInvested;
	private double resaleValueModifier = (GameFrame.getIntGameProperty ("tower.resaleValue"))/(double)100;
	
	public Tower(int t, int x, int y, TowerDefense p)
	{
		for (int i = 0; i < 5; i++){
			upgradeCosts[0][i]=GameFrame.getIntGameProperty ("tower.speed.upgrade."+i);
		}
		for (int i = 0; i < 5; i++){
			upgradeCosts[1][i]=GameFrame.getIntGameProperty ("tower.range.upgrade."+i);
		}
		for (int i = 0; i < 5; i++){
			upgradeCosts[2][i]=GameFrame.getIntGameProperty ("tower.damage.upgrade."+i);
		}
		
		speed=GameFrame.getIntGameProperty ("tower."+t+".speed");
		changeSpeed=GameFrame.getIntGameProperty ("tower."+t+".speed.upgrade");
		range=GameFrame.getIntGameProperty ("tower."+t+".range");
		changeRange=GameFrame.getIntGameProperty ("tower."+t+".range.upgrade");
		damage=GameFrame.getIntGameProperty ("tower."+t+".damage");
		changeDamage=GameFrame.getIntGameProperty ("tower."+t+".damage.upgrade");
		moneyInvested = GameFrame.getIntGameProperty ("tower."+t+".cost");	
				
		parent=p;
		type=t;
		
		setImage();
		
		addActionListener(parent.upgradePane);
		
		Thread thread=new Thread(this);
		thread.start();
	}
		
	public void run()
	{
		Enemy temp;
		
		while(parent.running&&alive)
		{
			temp=findTarget(parent);
			if (temp!=null)
			{
				bullet=new Bullet(getLocation(null), temp, type, parent);
				bullet.setBounds(getX(), getY(), 35, 20);
				shoot(bullet);
				bullet.start();
				
				temp.reduceHealth(damage);
		      
				try{Thread.sleep(speed);}
				catch(InterruptedException e){}
			}
			else
				try{Thread.sleep(100);}
				catch(InterruptedException e) {}
			temp=null;
		}
	}
	
	private synchronized void shoot(Bullet b)
	{
		try{parent.add(bullet, parent.BULLETLAYER);}
		catch(Exception e){}
	}
	
	private synchronized Enemy findTarget(TowerDefense parent)
	{
		Enemy temp=null;
		Point tempPoint=new Point();
		
		if (parent.enemyList.size()!=0)
			try
			{
				for (int x=0; x<parent.enemyList.size()&&temp==null; x++)
					if (parent.enemyList.get(x).isAlive()&&parent.enemyList.get(x).distanceFrom(getLocation(tempPoint))<=range)
						temp=parent.enemyList.get(x);
			}
			catch (Exception e) {System.out.println("Errored in Tower finding Enemy");}	
		
		return temp;
	}

	public void actionPerformed(ActionEvent e)
	{
		String catagory=e.getActionCommand();
		
		if (catagory.equals("0"))
		{
			speed-=changeSpeed;
			parent.changeMoney(-upgradeCosts[0][upgradeLevel[0]]);
			moneyInvested += upgradeCosts[0][upgradeLevel[0]];
			upgradeLevel[0]++;
		}
		else if (catagory.equals("1"))
		{
			range+=changeRange;
			parent.changeMoney(-upgradeCosts[1][upgradeLevel[1]]);
			moneyInvested += upgradeCosts[1][upgradeLevel[1]];
			upgradeLevel[1]++;
		}
		else if (catagory.equals("2"))
		{
			damage+=changeDamage;
			parent.changeMoney(-upgradeCosts[2][upgradeLevel[2]]);
			moneyInvested += upgradeCosts[2][upgradeLevel[2]];
			upgradeLevel[2]++;
		}
		else if (catagory.equals("3"))
		{
			setVisible(false);
			alive=false;
			parent.changeMoney((int)(resaleValueModifier * moneyInvested));
			parent.upgradePane.unselectTower();
			parent.remove(this);
			parent.towers.remove(this);
			return;
		}
		parent.upgradePane.actionPerformed(new ActionEvent(this,0,null));
	}
	
	public int[] getUpgrades()
	{
		return upgradeLevel;
	}
	
	public int[][] getCosts()
	{
		return upgradeCosts;
	}
	
	public int getType()
	{
		return type;
	}
	
	public void setImage()
	{
		switch(type)
		{
			case 1:
				setIcon(Images.TOWER1);
				setSelectedIcon(Images.TOWER1S);
				break;
			case 2:
				setIcon(Images.TOWER2);
				setSelectedIcon(Images.TOWER2S);
				break;
			case 3:
				setIcon(Images.TOWER3);
				setSelectedIcon(Images.TOWER3S);
				break;
			case 4:
				setIcon(Images.TOWER4);
				setSelectedIcon(Images.TOWER4S);
				break;
		}
	}
}
