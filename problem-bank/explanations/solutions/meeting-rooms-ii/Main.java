import java.io.*;
import java.util.*;

public class Main {
    static StreamTokenizer in = new StreamTokenizer(new InputStreamReader(System.in));

    static int next() throws IOException {
        in.nextToken();
        return (int) in.nval;
    }

    static int fewestRooms(int[][] meetings) {
        //@ sort
        int[] starts = new int[meetings.length];
        int[] ends = new int[meetings.length];
        for (int i = 0; i < meetings.length; i++) {
            starts[i] = meetings[i][0];
            ends[i] = meetings[i][1];
        }
        Arrays.sort(starts);
        Arrays.sort(ends);
        int rooms = 0, first = 0;
        for (int start : starts) {
            //@ reuse
            if (ends[first] <= start) {
                first++;
            //@ open
            } else {
                rooms++;
            }
        //@ -
        }
        //@ done
        return rooms;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        int[][] meetings = new int[next()][2];
        for (int[] pair : meetings) {
            pair[0] = next();
            pair[1] = next();
        }
        System.out.println(fewestRooms(meetings));
    //@ -
    }
}
