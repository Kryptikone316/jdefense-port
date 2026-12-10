/*Enemy Manager for Tower Defense Game by Aaron Fan*/

public class EnemyManager extends Thread
{
	private TowerDefense parent;
	
	public EnemyManager(TowerDefense t)
	{
		parent=t;
	}
	
	public void run()
	{
		while (!parent.running)
		{
			try{Thread.sleep(1000);}
			catch(InterruptedException e){}
		}
		while (parent.running)
		{
			for (int x=0; x<parent.enemyList.size()&&parent.enemyList.size()!=0; x++)
				moveEnemy(x);

			try{Thread.sleep(30);}
			catch(InterruptedException e){}
		}
	}
	
	private synchronized void moveEnemy(int x)
	{
		if (parent.enemyList.get(x).isAlive())
			parent.enemyList.get(x).advance();
	}
}