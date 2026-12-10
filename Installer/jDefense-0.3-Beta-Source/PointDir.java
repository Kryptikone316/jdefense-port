/*A Point that also has a direction, made by Aaron Fan*/

import java.awt.Point;

public class PointDir extends Point
{
	public static final int NORTH=0;
	public static final int EAST=1;
	public static final int SOUTH=2;
	public static final int WEST=3;
	public static final int END=4;
	
	private int direction;
	
	public PointDir(int x, int y, int dir)
	{
		super(x,y);
		direction=dir;
	}
	
	public int getDir()
	{
		return direction;
	}
	
	public boolean equals(PointDir in)
	{
		return super.equals(in);
	}
}