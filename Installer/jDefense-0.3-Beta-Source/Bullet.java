//This class is part of the JDefense game by Aaron Fan and Kurt Nelson. It
//provides the bullets' logic and functionality.
//Written by Aaron Fan. Licensed under the GNU Public License.

import javax.swing.JLabel;
import java.awt.Point;

public class Bullet extends JLabel implements Runnable
{
	private Point start;
	private Enemy end;
	private double slope, intercept, distance, temp;
	private int xDiff, yDiff;
	private TowerDefense parent;
	
	public Bullet(Point s, Enemy e, int t, TowerDefense p)
	{
		if (t==1)
			setIcon(Images.BULLET1);
		else if (t==2)
			setIcon(Images.BULLET2);
		else if (t==3)
			setIcon(Images.BULLET3);
		else if (t==4)
			setIcon(Images.BULLET4);
			
		parent=p;
			
		start=s;
		end=e;
		setVisible(true);
	}
	
	public void start()
	{
		Thread thread=new Thread(this);
		thread.start();
	}
	
	public void run()
	{
		distance=Math.sqrt(Math.pow(start.x-end.getX(), 2)+Math.pow(start.y-end.getY(), 2))/20.0;
		
		for (int x=0; x<distance; x++)
		{
			try{Thread.sleep(20);}
			catch(InterruptedException e){}
			
			if (((double)start.x-(double)end.getX())<0)
				slope=Math.PI;
			else
				slope=0;
			temp=((double)start.y-(double)end.getY())/((double)start.x-(double)end.getX());
			slope+=Math.atan(temp);
		
			xDiff=(int)Math.ceil(20*Math.cos(slope));
			yDiff=(int)Math.ceil(20*Math.sin(slope));
			move(xDiff, yDiff, true);
		}
		setVisible(false);
		destroy();
	}
	
	private synchronized void move(int xDiff, int yDiff, boolean hoohah)
	{
		if (getX()+xDiff<-35||getX()+xDiff>770||getY()+yDiff<-35||getY()+yDiff>490)
			setVisible(false);
		else
			setVisible(true);
		setLocation(getX()-xDiff, getY()-yDiff);
	}
	
	private synchronized void destroy()
	{
		parent.remove(this);
	}
}