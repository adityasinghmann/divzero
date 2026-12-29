import java.io.*;
import java.util.*;

public class Main {
    static StreamTokenizer in = new StreamTokenizer(new InputStreamReader(System.in));

    static int next() throws IOException {
        in.nextToken();
        return (int) in.nval;
    }

    static int bestStart(int[] gas, int[] cost) {
        //@ start
        int start = 0, tank = 0, total = 0;
        for (int i = 0; i < gas.length; i++) {
            //@ drive
            tank += gas[i] - cost[i];
            total += gas[i] - cost[i];
            //@ empty
            if (tank < 0) {
                start = i + 1;
                tank = 0;
            }
        //@ -
        }
        //@ done
        return total >= 0 ? start : -1;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        int[] gas = new int[next()];
        for (int i = 0; i < gas.length; i++) gas[i] = next();
        int[] cost = new int[next()];
        for (int i = 0; i < cost.length; i++) cost[i] = next();
        System.out.println(bestStart(gas, cost));
    //@ -
    }
}
