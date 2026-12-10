//This class is part of the JDefense game by Aaron Fan and Kurt Nelson. It
//represents the enemies on screen and their functionality. This class runs 
//in the AWT Thread and is managed by EnemyManager, which runs in a separate
//thread.
//Written by Aaron Fan. Licensed under the GNU Public License.

import javax.swing.JLabel;
import java.awt.Point;
import java.util.*;

public class Enemy extends JLabel
{
	//The direction of the steps this enemy takes.
	private int xChange=0, yChange=0;
	
	//The number of steps this enemy has made.
	private int moveCount=0;
	
	//How many steps to wait before moving, so that the enemies are evenly 
	//spaced.
	private int delayCount;
	
	//This enemy's current position relative to the map.
	private int  xCoor, yCoor;
	
	//The wave this enemy was made.
	private int wave;
	
	//Default enemy value
	private static int enemyValue = GameFrame.getIntGameProperty("enemy.bounty.starting");
	
	//This enemy's parent container.
	private TowerDefense parent;
	
	//The iterator containing the points.
	private PathNode curPoint;
	
	private boolean isAlive=true;
	private double health;
	
	//Enemy constuctor. W is the wave number. num is the ID. Sets health
	//for different enemies.
	public Enemy(PathNode c, int num, int w, int x, int y, TowerDefense p)
	{
		super(Images.ENEMY2);
		
		//For all even numbered enemy set their icons to ENEMY1
		if (num%2==0)
		{
			setIcon(Images.ENEMY1);
		}
		health=GameFrame.getIntGameProperty ("enemy.health.base")*Math.pow((double)GameFrame.getIntGameProperty("enemy.health.exponent")/100.0, w);	
		delayCount=8*num;
		xCoor=x;
		yCoor=y;
		wave=w;
		parent=p;
		curPoint=c;
	}
	
	//Reduces health of enemy	
	public void reduceHealth(int amount)
	{
		health -= amount;
		if (health <= 0)
		{
			//Delay the time before it dies so that it disappears when the 
			//bullet appears to hit it.
			try{Thread.sleep(250);}
			catch(InterruptedException e){}
			
			//Increase bounty
			enemyValue *= Math.pow((double)GameFrame.getIntGameProperty("enemy.bounty.exponent")/100.0, wave);
			parent.changeMoney(enemyValue);
			
			//Remove this enemy.
			isAlive=false;
			setVisible(false);
			parent.remove(this);
			parent.enemyList.remove(this);
		}
	}

	//Called by the EnemyManager class to move this enemy one step.
	public synchronized void advance()
	{
		//If the steps of delay is not zero do not move.
		if (delayCount!=0)
			delayCount--;
			
		//Otherwise move.
		else
		{
			if (moveCount==0)
			{
				//Find the next point to go to.
				if (curPoint.next()!=null)
				{
					xCoor=curPoint.getValue().x;
					yCoor=curPoint.getValue().y;
					
					switch(curPoint.getValue().getDir())
					{
						case PointDir.NORTH:
							xChange=0;
							yChange=-5;
							break;
						case PointDir.SOUTH:
							xChange=0;
							yChange=5;
							break;
						case PointDir.EAST:
							xChange=5;
							yChange=0;
							break;
						case PointDir.WEST:
							xChange=-5;
							yChange=0;
							break;
					}
					
					curPoint=curPoint.next();
										
					//Calculate the number of 5 pixel steps to the next corner.
					moveCount=(Math.abs(curPoint.getValue().x-xCoor)+Math.abs(curPoint.getValue().y-yCoor))*7;
				}
				
				//If there is no more waypoints to be gone to then this Enemy
				//has reached the end of the path and therefore is at the
				//castle. Decrement the citizens alive by one, and end the game
				//if there are no more citizens left.
				else
				{
					isAlive=false;
					setVisible(false);
					if (parent.citizens>0)
					{
						parent.citizens--;
						parent.citizenLabel.setText(Integer.toString(parent.citizens));
						if (parent.citizens==0)
							parent.endGame();
					}
				}
			}
			else
			{
				//If this enemy is off-screen set it to be invisible, otherwise
				//make it visible.
				if (getX()+xChange<-35||getX()+xChange>770||getY()+yChange<-35||getY()+yChange>490)
					setVisible(false);
				else
					setVisible(true);
				
				//Then move relative to the screen
				setLocation(getX()+xChange, getY()+yChange);
				moveCount--;
			}
		}
	}
	
	//Tells if enemy is alive
	public boolean isAlive()
	{
		return isAlive;
	}
	
	//Tell the enemy's distance from the input coordinates
	public double distanceFrom(Point in)
	{
		return Math.sqrt(Math.pow(in.x-getX(),2)+Math.pow(in.y-getY(),2));
	}
}
