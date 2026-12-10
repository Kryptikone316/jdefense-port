import java.lang.reflect.*;
import java.util.*;
public class Dump {
  static IdentityHashMap<PathNode,Integer> ids=new IdentityHashMap<>();
  static void dump(PathNode n){
    if(ids.containsKey(n)){return;}
    int id=ids.size(); ids.put(n,id);
    String kids="";
    for(int i=0;i<n.ends();i++){ PathNode c=n.next(i); dump(c); kids+=" "+ids.get(c);}
    PointDir p=n.getValue();
    System.out.println("  node "+id+" ("+p.x+","+p.y+") dir="+p.getDir()+" ->"+kids);
  }
  public static void main(String[] a) throws Exception {
    Field uf=sun.misc.Unsafe.class.getDeclaredField("theUnsafe"); uf.setAccessible(true);
    sun.misc.Unsafe u=(sun.misc.Unsafe)uf.get(null);
    GameFrame g=(GameFrame)u.allocateInstance(GameFrame.class);
    Method pm=GameFrame.class.getDeclaredMethod("parseMap",int.class,String.class); pm.setAccessible(true);
    for(String m:a){
      Object code=pm.invoke(g,10,"maps/"+m+".map");
      Field th=GameFrame.class.getDeclaredField("tempHeads"); th.setAccessible(true);
      Field te=GameFrame.class.getDeclaredField("tEnds"); te.setAccessible(true);
      LinkedList<PathNode> heads=(LinkedList<PathNode>)th.get(g);
      System.out.println("MAP "+m+" code="+code+" ends="+te.get(g)+" heads="+heads.size());
      ids.clear();
      for(PathNode h:heads){System.out.println(" head"); dump(h);}
    }
  }
}
