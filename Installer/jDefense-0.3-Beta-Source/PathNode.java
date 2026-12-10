import java.util.ArrayList;
import java.util.Random;

public class PathNode
{
	private ArrayList<PathNode> next=new ArrayList<PathNode>(4);
	private PointDir value=null;
	
	public PathNode(PointDir p)
	{
		value=p;
	}
	
	public PathNode setNext(PathNode n)
	{
		next.add(n);
		return n;
	}

	public PointDir getValue()
	{
		return value;
	}
	
	public PathNode next()
	{
		if (next.size()>0)
		{
			Random rnd=new Random();
			return next.get(rnd.nextInt(next.size()));
		}
		return null;
	}
	
	public PathNode next(int x)
	{
		if (next.size()>x)
			return next.get(x);
		return null;
	}
	
	public int ends()
	{
		return next.size();
	}
	
	public boolean manyEnds()
	{
		return next.size()>1;
	}
	
	public PathNode contains(PointDir in)
	{
		return containsHelper(next(0), in);
	}
	
	private PathNode containsHelper(PathNode cur, PointDir in)
	{
		if (cur==null)
			return null;
		if (cur.getValue().equals(in))
			return cur;
		PathNode blah=null;
		for (int x=0; x<cur.ends(); x++)
		{
			blah=containsHelper(cur.next(x), in);
			if (blah!=null)
				return blah;
		}
		return null;
	}
}