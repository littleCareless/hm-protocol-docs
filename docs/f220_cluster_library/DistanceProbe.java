import java.util.*;
import java.lang.reflect.*;
public class DistanceProbe {
 public static void main(String[] args) throws Exception {
  Locale.setDefault(Locale.CHINA);
  Class<?> c=Class.forName("com.hkmc.cluster.NavigationCluster$DistanceInfo");
  Constructor<?> ctor=c.getDeclaredConstructors()[0]; ctor.setAccessible(true);
  for(int d:new int[]{-1,0,999,1000,1001,1049,1050,1099,1950,2000,3299,99949,99999,100000,100999}) {
   try {
    Object x=ctor.newInstance(null,d);
    System.out.println(d+" "+c.getMethod("getUnit").invoke(x)+" "+c.getMethod("getOverDecimal").invoke(x)+" "+c.getMethod("getUnderDecimal").invoke(x));
   } catch(InvocationTargetException e){System.out.println(d+" "+e.getCause());}
  }
 }
}
